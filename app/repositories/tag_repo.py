from __future__ import annotations

from db import get_pool
from models.tag import TagRead, TagWithCount


async def list_all() -> list[TagRead]:
    pool = get_pool()
    rows = await pool.fetch("SELECT tag_id, tag_name FROM tag ORDER BY tag_name")
    return [TagRead(**dict(r)) for r in rows]


async def get_or_create(tag_name: str) -> TagRead:
    pool = get_pool()
    row = await pool.fetchrow("SELECT tag_id, tag_name FROM tag WHERE tag_name = $1", tag_name)
    if row:
        return TagRead(**dict(row))
    row = await pool.fetchrow(
        "INSERT INTO tag (tag_name) VALUES ($1) ON CONFLICT (tag_name) DO UPDATE SET tag_name = EXCLUDED.tag_name RETURNING tag_id, tag_name",
        tag_name,
    )
    return TagRead(**dict(row))


async def tags_with_count() -> list[TagWithCount]:
    pool = get_pool()
    rows = await pool.fetch(
        """SELECT t.tag_id, t.tag_name, COUNT(pt.photo_id) AS photo_count
           FROM tag t
           LEFT JOIN photo_tag pt USING (tag_id)
           GROUP BY t.tag_id, t.tag_name
           ORDER BY photo_count DESC, t.tag_name"""
    )
    return [TagWithCount(**dict(r)) for r in rows]


async def link_photo_tags(photo_id: int, tag_ids: list[int]) -> None:
    pool = get_pool()
    async with pool.acquire() as conn:
        await conn.executemany(
            "INSERT INTO photo_tag (photo_id, tag_id) VALUES ($1, $2) ON CONFLICT DO NOTHING",
            [(photo_id, tid) for tid in tag_ids],
        )


async def get_tags_for_photo(photo_id: int) -> list[TagRead]:
    pool = get_pool()
    rows = await pool.fetch(
        """SELECT t.tag_id, t.tag_name
           FROM tag t JOIN photo_tag pt USING (tag_id)
           WHERE pt.photo_id = $1
           ORDER BY t.tag_name""",
        photo_id,
    )
    return [TagRead(**dict(r)) for r in rows]
