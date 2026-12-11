from fastapi import APIRouter, Depends, HTTPException, status, Request, Response
import secrets
from fastapi.responses import RedirectResponse
import traceback
import os
from urllib.parse import urlencode
import httpx
from DB.db_config import get_db
from sqlmodel import select, Session
from DB.models import Github_Repo_Details, OAuth_User_Details
from Authentications import encrypt, decrypt
from datetime import datetime, timedelta, timezone

router = APIRouter(prefix="/github-auth", tags=["GitHub Auth"])

GITHUB_CLIENT_ID=os.getenv("GITHUB_CLIENT_ID")
GITHUB_CLIENT_SECRET=os.getenv("GITHUB_CLIENT_SECRET")
GITHUB_CALLBACK_URL=os.getenv("GITHUB_CALLBACK_URL")


@router.get("/login")
async def github_login(request: Request):

    # Generate CSRF protection state
    state = secrets.token_urlsafe(32)
    request.session["oauth_state"] = state

    params = {
        "client_id": GITHUB_CLIENT_ID,
        "redirect_uri": GITHUB_CALLBACK_URL,
        "scope": "read:user",
        "state": state
    }
    github_url = (
        "https://github.com/login/oauth/authorize?" + urlencode(params)
    )
    return RedirectResponse(github_url)


@router.get("/callback")
async def github_callback(request: Request, code: str, state: str, session: Session = Depends(get_db)):
    # 1. Validate state
    saved_state = request.session.pop("oauth_state", None)

    if not saved_state or not secrets.compare_digest(saved_state, state):
        raise HTTPException(
            status_code=400,
            detail="Invalid OAuth state"
        )

    # 2. Exchange authorization code for access token
    async with httpx.AsyncClient(timeout=20.0) as client:
        token_response = await client.post(
            "https://github.com/login/oauth/access_token",
            headers={
                "Accept": "application/json"
            },
            data={
                "client_id": GITHUB_CLIENT_ID,
                "client_secret": GITHUB_CLIENT_SECRET,
                "code": code,
                "redirect_uri": GITHUB_CALLBACK_URL
            }
        )

        token_response.raise_for_status()
        token_data = token_response.json()
        access_token = token_data.get("access_token")

        if not access_token:
            raise HTTPException(
                status_code=400,
                detail=token_data.get(
                    "error_description",
                    "GitHub token exchange failed"
                )
            )

        # 3. Extract token information
        scopes = token_data.get("scope", "")
        expires_in = token_data.get("expires_in")

        access_token_expires_at = (datetime.now(timezone.utc) + timedelta(seconds=expires_in) if expires_in is not None else None)

        # 4. Fetch GitHub profile
        user_response = await client.get(
            "https://api.github.com/user",
            headers={
                "Authorization": f"Bearer {access_token}",
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28"
            }
        )

        user_response.raise_for_status()
        github_user = user_response.json()

    # 5. Extract GitHub user information
    github_id = github_user.get("id")

    if github_id is None:
        raise HTTPException(
            status_code=400,
            detail="GitHub user ID not found"
        )

    username = github_user.get("login")
    avatar_url = github_user.get("avatar_url")
    # 6. Encrypt access token
    encrypted_access_token = encrypt(access_token)

    # 7. Check whether GitHub user already exists
    query = select(OAuth_User_Details).where(
        OAuth_User_Details.github_id == github_id
    )

    result = session.exec(query).first()
    now = datetime.now(timezone.utc)

    if result is None:
        # 8. Create new GitHub user
        print("Encrypted token exists:", encrypted_access_token is not None)
        print("Encrypted token type:", type(encrypted_access_token))

        user_entry = OAuth_User_Details(
            github_id=github_id,
            user_name=username,
            avatar_url=avatar_url,
            access_token_encripted=encrypted_access_token,
            access_token_expires_at=access_token_expires_at,
            scopes=scopes,
            created_at=now,
            last_login_at=now
        )
        session.add(user_entry)
        message = "GitHub account connected successfully"
    else:
        # 9. Update existing GitHub user
        result.user_name = username
        result.avatar_url = avatar_url
        result.access_token_encripted = encrypted_access_token
        result.access_token_expires_at = access_token_expires_at
        result.scopes = scopes
        result.last_login_at = now
        session.add(result)
        message = "GitHub account updated successfully"

    # 10. Save changes
    try:
        session.commit()

    except Exception:
        traceback.print_exc()
        session.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to save GitHub account"
        )

    return {
        "message": message,
        "github_user": {
            "github_id": github_id,
            "username": username,
            "avatar_url": avatar_url
        },
        "scopes": scopes,
        "connected": True
    }
