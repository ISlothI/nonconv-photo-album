from __future__ import annotations

from models.rating import RatingCreate, RatingRead
from repositories import rating_repo


async def rate_photo(user_id: int, data: RatingCreate) -> RatingRead:
    return await rating_repo.upsert(data.photo_id, user_id, data.rating)


async def get_avg_rating(photo_id: int) -> float | None:
    return await rating_repo.get_avg_rating(photo_id)
