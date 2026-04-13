from __future__ import annotations

from models.stats import BestPhoto, TopUploader, UploadStat
from repositories import stats_repo


async def top_uploaders(limit: int = 10) -> list[TopUploader]:
    return await stats_repo.top_uploaders(limit)


async def upload_stats_monthly() -> list[UploadStat]:
    return await stats_repo.upload_stats_monthly()


async def best_photos_per_tag() -> list[BestPhoto]:
    return await stats_repo.best_photos_per_tag()
