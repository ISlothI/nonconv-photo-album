from __future__ import annotations

import asyncpg

from db import get_pool
from models.user import UserInDB, UserRead


async def get_by_id(user_id: int) -> UserRead | None:
    pool = get_pool()
    row = await pool.fetchrow(
        "SELECT user_id, username, email FROM app_user WHERE user_id = $1",
        user_id,
    )
    return UserRead(**dict(row)) if row else None


async def get_by_username(username: str) -> UserInDB | None:
    pool = get_pool()
    row = await pool.fetchrow(
        "SELECT user_id, username, email, password_hash FROM app_user WHERE username = $1",
        username,
    )
    return UserInDB(**dict(row)) if row else None


async def create(username: str, email: str, password_hash: str) -> UserRead:
    pool = get_pool()
    row = await pool.fetchrow(
        """INSERT INTO app_user (username, email, password_hash)
           VALUES ($1, $2, $3)
           RETURNING user_id, username, email""",
        username,
        email,
        password_hash,
    )
    return UserRead(**dict(row))


async def list_all() -> list[UserRead]:
    pool = get_pool()
    rows = await pool.fetch("SELECT user_id, username, email FROM app_user ORDER BY username")
    return [UserRead(**dict(r)) for r in rows]
