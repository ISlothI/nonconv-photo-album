from __future__ import annotations

from pydantic import BaseModel, EmailStr


class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str


class UserRead(BaseModel):
    user_id: int
    username: str
    email: EmailStr


class UserInDB(UserRead):
    password_hash: str
