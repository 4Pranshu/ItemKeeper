from typing import Optional

from pydantic import EmailStr
from sqlmodel import SQLModel, Field


# ── Database Table Model ──────────────────────────────────
class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(min_length=3, max_length=50, unique=True)
    email: EmailStr = Field(unique=True)
    hashed_password: str
    is_active: bool = Field(default=True)


# ── UserRegister ──────────────────────────────────
class UserRegister(SQLModel):
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(min_length=6)


# ── Request Schema (Login) ──────────────────────────────────
class UserLogin(SQLModel):
    email: EmailStr
    password: str


# ── UserResponse ──────────────────────────────────
class UserResponse(SQLModel):
    id: int
    username: str
    email: EmailStr
    is_active: bool


# ── Token ──────────────────────────────────
class Token(SQLModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshTokenRequest(SQLModel):
    refresh_token: str
