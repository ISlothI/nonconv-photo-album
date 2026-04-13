from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel

from models.user import UserRead
from models.location import CityRead
from models.tag import TagRead


class PhotoCreate(BaseModel):
    taken_in_city_id: int | None = None


class PhotoRead(BaseModel):
    photo_id: int
    uploaded_by: UserRead
    city: CityRead | None = None
    storage_path: str
    upload_date: datetime
    tags: list[TagRead] = []
    avg_rating: float | None = None


class PhotoDetail(PhotoRead):
    similar_photos: list[PhotoRead] = []
    user_rating: int | None = None
