from __future__ import annotations

from pydantic import BaseModel


class TagRead(BaseModel):
    tag_id: int
    tag_name: str
    embedding: list[float] | None = None


class TagWithCount(TagRead):
    photo_count: int
