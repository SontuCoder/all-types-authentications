from sqlmodel import SQLModel, Field
from pydantic import field_validator
import re
from datetime import datetime, timezone
from uuid import UUID


class User(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    username: str = Field(nullable=False, unique=True, index=True)
    password: str = Field(nullable=False)

class Session_Record(SQLModel, table=True):
    session_id: str = Field(nullable=False, primary_key=True)
    user_id: int = Field(nullable=False, foreign_key="user.id", index=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), nullable=False)
    last_activity_at: datetime = Field(default=lambda: datetime.now(timezone.utc), nullable=False)
    expires_at: datetime = Field(nullable=False)
    is_active: bool = Field(default=True, nullable=False)

class User_Create(SQLModel):
    username: str
    password: str

    @field_validator("username")
    @classmethod
    def validate_name(cls, value:str):
        if not value.strip():
            raise ValueError("Name should be not empty")
        return value

    @field_validator("password")
    @classmethod
    def check_password(cls, value: str):

        checks = {
            "Minimum 8 characters": lambda v: len(v) >= 8,
            "At least 1 Capital letter": lambda v: bool(re.search(r"[A-Z]", v)),
            "At least 1 Number": lambda v: bool(re.search(r"\d", v)),
            "At least 1 Special character": lambda v: bool(
                re.search(r"[^A-Za-z0-9\s/]", v)
            ),
            "No Spaces": lambda v: not bool(re.search(r"\s", v)),
            "No Slash": lambda v: "/" not in v
        }

        errors = []

        for condition, check in checks.items():
            if not check(value):
                errors.append(condition)

        if errors:
            raise ValueError(
                "Password validation failed: " + ", ".join(errors)
            )

        return value

class User_Response(SQLModel):
    id: int
    username: str

class User_JWT_Response(SQLModel):
    access_token: str
    user: User_Response

class User_Refresh_token_Record(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    refresh_token_hash: str = Field(default=None, nullable=False, index=True)
    user_id: int = Field(nullable=False, index=True, foreign_key="user.id")
    revoked_at: datetime | None = Field(default=None, nullable=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), nullable=False)
    expires_at: datetime = Field(nullable=False)


class OAuth_User_Details(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    github_id: int = Field(nullable=False, unique=True, index=True)
    user_name: str = Field(nullable=False)
    avatar_url: str | None = Field(nullable=True, default=None)
    access_token_encripted: str = Field(nullable=False)
    access_token_expires_at: datetime | None = Field(default=None)
    scopes: str = Field(nullable=False)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), nullable=False)
    last_login_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), nullable=False)

class Github_Repo_Details(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    github_repo_id: int = Field(nullable=False, unique=True, index=True)
    repo_name: str = Field(nullable=False, index=True)
    is_private: bool = Field(nullable=False)
    html_url: str = Field(nullable=False, unique=True, index=True)
    selected_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), nullable=False)



