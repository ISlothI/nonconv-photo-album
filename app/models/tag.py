from __future__ import annotations

from pydantic import BaseModel


class TagRead(BaseModel):
    tag_id: int
    tag_name: str


class TagWithCount(TagRead):
    photo_count: int
