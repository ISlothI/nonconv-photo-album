from __future__ import annotations

from db import get_pool
from models.stats import BestPhoto, TopUploader, UploadStat


async def top_uploaders(limit: int = 10) -> list[TopUploader]:
    pool = get_pool()
    rows = await pool.fetch(
        """SELECT u.user_id, u.username, COUNT(p.photo_id) AS photo_count
           FROM app_user u
           JOIN photo p ON p.uploaded_by_user_id = u.user_id
           GROUP BY u.user_id, u.username
           ORDER BY photo_count DESC
           LIMIT $1""",
        limit,
    )
    return [TopUploader(**dict(r)) for r in rows]


async def upload_stats_monthly() -> list[UploadStat]:
    pool = get_pool()
    rows = await pool.fetch(
        """SELECT to_char(upload_date, 'YYYY-MM') AS period,
                  COUNT(*) AS count
           FROM photo
           GROUP BY period
           ORDER BY period"""
    )
    return [UploadStat(**dict(r)) for r in rows]


async def best_photos_per_tag(limit_per_tag: int = 1) -> list[BestPhoto]:
    pool = get_pool()
    rows = await pool.fetch(
        """SELECT DISTINCT ON (t.tag_id)
                  p.photo_id, p.storage_path, t.tag_name,
                  AVG(pr.rating)::float AS avg_rating
           FROM tag t
           JOIN photo_tag pt USING (tag_id)
           JOIN photo p USING (photo_id)
           JOIN photo_rating pr ON pr.photo_id = p.photo_id
           GROUP BY t.tag_id, t.tag_name, p.photo_id, p.storage_path
           ORDER BY t.tag_id, avg_rating DESC"""
    )
    return [BestPhoto(**dict(r)) for r in rows]
