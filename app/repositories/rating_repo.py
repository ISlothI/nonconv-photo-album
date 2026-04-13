from __future__ import annotations

from db import get_pool
from models.rating import RatingRead


async def upsert(photo_id: int, user_id: int, rating: int) -> RatingRead:
    pool = get_pool()
    row = await pool.fetchrow(
        """INSERT INTO photo_rating (photo_id, user_id, rating)
           VALUES ($1, $2, $3)
           ON CONFLICT (photo_id, user_id) DO UPDATE SET rating = EXCLUDED.rating, rated_at = now()
           RETURNING rating_id, photo_id, user_id, rating, rated_at""",
        photo_id,
        user_id,
        rating,
    )
    return RatingRead(**dict(row))


async def get_user_rating(photo_id: int, user_id: int) -> int | None:
    pool = get_pool()
    row = await pool.fetchrow(
        "SELECT rating FROM photo_rating WHERE photo_id = $1 AND user_id = $2",
        photo_id,
        user_id,
    )
    return row["rating"] if row else None


async def get_avg_rating(photo_id: int) -> float | None:
    pool = get_pool()
    row = await pool.fetchrow(
        "SELECT AVG(rating)::float AS avg_rating FROM photo_rating WHERE photo_id = $1",
        photo_id,
    )
    return row["avg_rating"] if row else None
