from fastapi import APIRouter, Depends, HTTPException, status, Request, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from DB.models import User_Create, User, User_Response, User_JWT_Response, User_Refresh_token_Record
from sqlmodel import Session, select
from DB.db_config import get_db
from .password import (hash_pass, verify_pass, create_jwt, 
                    generate_secure_token, hash_token, 
                    set_cookie_helper, decode_access_token, get_cookie_helper)
from datetime import datetime, timezone, timedelta
import os
from uuid import UUID
import traceback
import jwt

route = APIRouter(prefix="/jwt-auth", tags=["JWT Auth"])
REFRESH_TOKEN_EXPIRE_DAYS=int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS"))
bearer_scheme = HTTPBearer(auto_error=False)
isProd = bool(os.getenv("IsProduction"))


@route.post("", response_model=User_JWT_Response, status_code=status.HTTP_201_CREATED)
def get_register(user:User_Create, response: Response, session: Session=Depends(get_db)):
    username, password=user.username, user.password
    now = datetime.now(timezone.utc)
    try:
        query = select(User).where(User.username==username)
        result=session.exec(query).first()
        if result:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="User already exist with this username"
            )
        password = hash_pass(password)
    
        data = User(username=username, password=password)
        session.add(data)
        session.flush()
        access_token = create_jwt(data.id)
        refresh_token = generate_secure_token()
        hashed_refresh = hash_token(refresh_token)
        refresh_token_expire = now+timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
        new_refresh_token = User_Refresh_token_Record(
            refresh_token_hash=hashed_refresh,
            user_id=data.id,
            expires_at=refresh_token_expire
        )
        session.add(new_refresh_token)
        session.commit()
        set_cookie_helper("refresh_token", refresh_token, response, int((refresh_token_expire-now).total_seconds()))
        return User_JWT_Response(
            access_token=access_token,
            user=User_Response(
                id=data.id,
                username=data.username
            )
        )
    except HTTPException:
        session.rollback()
        raise
    except Exception:
        session.rollback()
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create new user."
        )

@route.get("", response_model=User_Response, status_code=status.HTTP_200_OK)
def get_me(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme), session: Session=Depends(get_db)):
    try:
        if credentials is None or credentials.scheme.lower() != "bearer":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication credentials are missing.",
                headers={"WWW-Authenticate": "Bearer"}
            )
        payload = decode_access_token(credentials.credentials)
        user_id = int(payload["sub"])
        user = session.get(User, user_id)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found."
            )
        return User_Response(id=user.id, username=user.username)
    except HTTPException:
        raise
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Access token has expired.",
            headers={"WWW-Authenticate": "Bearer"}
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid access token.",
            headers={"WWW-Authenticate": "Bearer"}
        )
    except Exception:
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get user."
        )

@route.post("/login", response_model=User_JWT_Response, status_code=status.HTTP_200_OK)
def get_loged_in(user: User_Create, response:Response, session: Session=Depends(get_db)):
    username, password=user.username, user.password
    now = datetime.now(timezone.utc)
    try:
        query = select(User).where(User.username==username)
        result=session.exec(query).first()
        if result is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Wrong Credential."
            )
        if not verify_pass(password, result.password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Wrong Credential."
            )
        access_token = create_jwt(result.id)
        query = select(User_Refresh_token_Record).where(User_Refresh_token_Record.user_id==result.id, 
                                                        User_Refresh_token_Record.revoked_at.is_(None))
        existing_tokens = session.exec(query).all()
        
        for token in existing_tokens:
            token.revoked_at = now

        refresh_token = generate_secure_token()
        hashed_refresh = hash_token(refresh_token)
        refresh_token_expire = now+timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
        new_refresh_token = User_Refresh_token_Record(
            refresh_token_hash=hashed_refresh,
            user_id=result.id,
            expires_at=refresh_token_expire
        )
        session.add(new_refresh_token)
        session.commit()
        set_cookie_helper("refresh_token", refresh_token, response, int((refresh_token_expire-now).total_seconds()))
        return User_JWT_Response(
            access_token=access_token,
            user=User_Response(
                id=result.id,
                username=result.username
            )
        )
    except HTTPException:
        session.rollback()
        raise
    except Exception:
        session.rollback()
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to login user."
        )

@route.post("/refresh", response_model=User_JWT_Response, status_code=status.HTTP_200_OK)
def refresh_token(request: Request, response:Response, credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme), session: Session=Depends(get_db)):
    now = datetime.now(timezone.utc)
    try:
        cookie_data = get_cookie_helper("refresh_token", request)
        hased_cookie = hash_token(cookie_data)
        query = select(User_Refresh_token_Record).where(User_Refresh_token_Record.refresh_token_hash==hased_cookie)
        existing_cookie = session.exec(query).first()
        if existing_cookie is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token."
            )
        if existing_cookie.revoked_at:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token already used."
            )
        if existing_cookie.expires_at <= now:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token expired."
            )
        user = session.get(User, existing_cookie.user_id)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found."
            )
        existing_cookie.revoked_at = now
        new_refresh_token = generate_secure_token()
        new_refresh_hash = hash_token(new_refresh_token)
        refresh_token_expire = now+timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
        new_access_token = create_jwt(user.id)
        new_token_record = User_Refresh_token_Record(
            refresh_token_hash=new_refresh_hash,
            user_id=user.id,
            expires_at=refresh_token_expire
        )

        session.add(new_token_record)
        session.commit()
        set_cookie_helper("refresh_token", new_refresh_token, response, int((refresh_token_expire-now).total_seconds()))
        return User_JWT_Response(
            access_token=new_access_token,
            user=User_Response(
                id=user.id,
                username=user.username
            )
        )
    except HTTPException:
        session.rollback()
        raise
    except Exception:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to refresh token."
        )

@route.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    request: Request,
    response: Response,
    session: Session = Depends(get_db)
):
    try:
        refresh_token = get_cookie_helper("refresh_token", request)
        token_hash = hash_token(refresh_token)

        existing_token = session.exec(
            select(User_Refresh_token_Record).where(
                User_Refresh_token_Record.refresh_token_hash == token_hash
            )
        ).first()

        if existing_token and existing_token.revoked_at is None:
            existing_token.revoked_at = datetime.now(timezone.utc)
            session.add(existing_token)
            session.commit()

        response.delete_cookie(
            key="refresh_token",
            path="/",
            httponly=True,
            secure=isProd,
            samesite="none" if isProd else "lax"
        )

    except HTTPException:
        raise
    except Exception:
        session.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Logout failed."
        )