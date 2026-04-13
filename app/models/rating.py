from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class RatingCreate(BaseModel):
    photo_id: int
    rating: int = Field(ge=1, le=5)


class RatingRead(BaseModel):
    rating_id: int
    photo_id: int
    user_id: int
    rating: int
    rated_at: datetime
