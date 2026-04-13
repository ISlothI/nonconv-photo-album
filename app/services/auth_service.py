from __future__ import annotations

import bcrypt

from models.user import UserCreate, UserRead
from repositories import user_repo


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(password.encode(), password_hash.encode())


async def register(data: UserCreate) -> UserRead:
    pw_hash = hash_password(data.password)
    return await user_repo.create(data.username, data.email, pw_hash)


async def get_user_by_id(user_id: int) -> UserRead | None:
    return await user_repo.get_by_id(user_id)


async def login(username: str, password: str) -> UserRead | None:
    user = await user_repo.get_by_username(username)
    if user is None:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return UserRead(user_id=user.user_id, username=user.username, email=user.email)
