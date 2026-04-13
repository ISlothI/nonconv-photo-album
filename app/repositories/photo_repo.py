from __future__ import annotations

from db import get_pool
from models.location import CityRead, CountryRead
from models.photo import PhotoRead
from models.tag import TagRead
from models.user import UserRead
from repositories import tag_repo, rating_repo


async def _row_to_photo(row: dict, pool=None) -> PhotoRead:
    """Convert a raw DB row into a PhotoRead, fetching tags and avg_rating."""
    photo_id = row["photo_id"]
    tags = await tag_repo.get_tags_for_photo(photo_id)
    avg_rating = await rating_repo.get_avg_rating(photo_id)
    city = None
    if row["city_id"] is not None:
        city = CityRead(
            city_id=row["city_id"],
            city_name=row["city_name"],
            postal_code=row["postal_code"],
            country=CountryRead(country_code=row["country_code"], country_name=row["country_name"]),
        )
    return PhotoRead(
        photo_id=photo_id,
        uploaded_by=UserRead(user_id=row["user_id"], username=row["username"], email=row["email"]),
        city=city,
        storage_path=row["storage_path"],
        upload_date=row["upload_date"],
        tags=tags,
        avg_rating=avg_rating,
    )


_BASE_SELECT = """
    SELECT p.photo_id, p.storage_path, p.upload_date, p.embedding,
           u.user_id, u.username, u.email,
           c.city_id, c.city_name, c.postal_code,
           co.country_code, co.country_name
    FROM photo p
    JOIN app_user u ON u.user_id = p.uploaded_by_user_id
    LEFT JOIN city c ON c.city_id = p.taken_in_city_id
    LEFT JOIN country co ON co.country_code = c.country_code
"""


async def create(
    uploaded_by_user_id: int,
    taken_in_city_id: int | None,
    storage_path: str,
    embedding: list[float] | None = None,
) -> int:
    pool = get_pool()
    emb_str = None
    if embedding:
        emb_str = "[" + ",".join(str(v) for v in embedding) + "]"
    row = await pool.fetchrow(
        """INSERT INTO photo (uploaded_by_user_id, taken_in_city_id, storage_path, embedding)
           VALUES ($1, $2, $3, $4::vector)
           RETURNING photo_id""",
        uploaded_by_user_id,
        taken_in_city_id,
        storage_path,
        emb_str,
    )
    return row["photo_id"]


async def get_by_id(photo_id: int) -> PhotoRead | None:
    pool = get_pool()
    row = await pool.fetchrow(f"{_BASE_SELECT} WHERE p.photo_id = $1", photo_id)
    if not row:
        return None
    return await _row_to_photo(dict(row))


async def list_photos(
    limit: int = 24,
    offset: int = 0,
    tag_id: int | None = None,
    city_id: int | None = None,
    user_id: int | None = None,
) -> list[PhotoRead]:
    pool = get_pool()
    conditions: list[str] = []
    params: list = []
    idx = 1

    if tag_id is not None:
        conditions.append(f"p.photo_id IN (SELECT photo_id FROM photo_tag WHERE tag_id = ${idx})")
        params.append(tag_id)
        idx += 1
    if city_id is not None:
        conditions.append(f"p.taken_in_city_id = ${idx}")
        params.append(city_id)
        idx += 1
    if user_id is not None:
        conditions.append(f"p.uploaded_by_user_id = ${idx}")
        params.append(user_id)
        idx += 1

    where = (" WHERE " + " AND ".join(conditions)) if conditions else ""
    query = f"{_BASE_SELECT} {where} ORDER BY p.upload_date DESC LIMIT ${idx} OFFSET ${idx+1}"
    params.extend([limit, offset])

    rows = await pool.fetch(query, *params)
    return [await _row_to_photo(dict(r)) for r in rows]


async def count_photos(
    tag_id: int | None = None,
    city_id: int | None = None,
    user_id: int | None = None,
) -> int:
    pool = get_pool()
    conditions: list[str] = []
    params: list = []
    idx = 1

    if tag_id is not None:
        conditions.append(f"photo_id IN (SELECT photo_id FROM photo_tag WHERE tag_id = ${idx})")
        params.append(tag_id)
        idx += 1
    if city_id is not None:
        conditions.append(f"taken_in_city_id = ${idx}")
        params.append(city_id)
        idx += 1
    if user_id is not None:
        conditions.append(f"uploaded_by_user_id = ${idx}")
        params.append(user_id)
        idx += 1

    where = (" WHERE " + " AND ".join(conditions)) if conditions else ""
    row = await pool.fetchrow(f"SELECT COUNT(*) AS cnt FROM photo {where}", *params)
    return row["cnt"]


async def find_similar(photo_id: int, limit: int = 6) -> list[PhotoRead]:
    pool = get_pool()
    rows = await pool.fetch(
        f"""
        {_BASE_SELECT}
        WHERE p.photo_id != $1
          AND p.embedding IS NOT NULL
          AND (SELECT embedding FROM photo WHERE photo_id = $1) IS NOT NULL
        ORDER BY p.embedding <=> (SELECT embedding FROM photo WHERE photo_id = $1)
        LIMIT $2
        """,
        photo_id,
        limit,
    )
    return [await _row_to_photo(dict(r)) for r in rows]


async def delete(photo_id: int) -> bool:
    pool = get_pool()
    result = await pool.execute("DELETE FROM photo WHERE photo_id = $1", photo_id)
    return result == "DELETE 1"
