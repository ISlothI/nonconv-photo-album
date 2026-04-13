from __future__ import annotations

from pydantic import BaseModel


class TopUploader(BaseModel):
    user_id: int
    username: str
    photo_count: int


class UploadStat(BaseModel):
    period: str
    count: int


class BestPhoto(BaseModel):
    photo_id: int
    storage_path: str
    avg_rating: float
    tag_name: str
