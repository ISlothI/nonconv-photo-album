from __future__ import annotations

from models.tag import TagRead, TagWithCount
from repositories import tag_repo


async def list_tags() -> list[TagRead]:
    return await tag_repo.list_all()


async def tags_with_count() -> list[TagWithCount]:
    return await tag_repo.tags_with_count()
