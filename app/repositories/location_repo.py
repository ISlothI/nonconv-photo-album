from __future__ import annotations

from db import get_pool
from models.location import CityRead, CityWithCount, CountryRead


async def list_countries() -> list[CountryRead]:
    pool = get_pool()
    rows = await pool.fetch("SELECT country_code, country_name FROM country ORDER BY country_name")
    return [CountryRead(**dict(r)) for r in rows]


async def get_country(code: str) -> CountryRead | None:
    pool = get_pool()
    row = await pool.fetchrow("SELECT country_code, country_name FROM country WHERE country_code = $1", code)
    return CountryRead(**dict(row)) if row else None


async def create_country(code: str, name: str) -> CountryRead:
    pool = get_pool()
    row = await pool.fetchrow(
        "INSERT INTO country (country_code, country_name) VALUES ($1, $2) RETURNING country_code, country_name",
        code,
        name,
    )
    return CountryRead(**dict(row))


async def list_cities(country_code: str | None = None) -> list[CityRead]:
    pool = get_pool()
    if country_code:
        rows = await pool.fetch(
            """SELECT c.city_id, c.city_name, c.postal_code,
                      co.country_code, co.country_name
               FROM city c JOIN country co USING (country_code)
               WHERE c.country_code = $1
               ORDER BY c.city_name""",
            country_code,
        )
    else:
        rows = await pool.fetch(
            """SELECT c.city_id, c.city_name, c.postal_code,
                      co.country_code, co.country_name
               FROM city c JOIN country co USING (country_code)
               ORDER BY co.country_name, c.city_name"""
        )
    return [
        CityRead(
            city_id=r["city_id"],
            city_name=r["city_name"],
            postal_code=r["postal_code"],
            country=CountryRead(country_code=r["country_code"], country_name=r["country_name"]),
        )
        for r in rows
    ]


async def get_city(city_id: int) -> CityRead | None:
    pool = get_pool()
    row = await pool.fetchrow(
        """SELECT c.city_id, c.city_name, c.postal_code,
                  co.country_code, co.country_name
           FROM city c JOIN country co USING (country_code)
           WHERE c.city_id = $1""",
        city_id,
    )
    if not row:
        return None
    return CityRead(
        city_id=row["city_id"],
        city_name=row["city_name"],
        postal_code=row["postal_code"],
        country=CountryRead(country_code=row["country_code"], country_name=row["country_name"]),
    )


async def create_city(country_code: str, city_name: str, postal_code: str) -> CityRead:
    pool = get_pool()
    row = await pool.fetchrow(
        """INSERT INTO city (country_code, city_name, postal_code)
           VALUES ($1, $2, $3) RETURNING city_id""",
        country_code,
        city_name,
        postal_code,
    )
    city_id = row["city_id"]
    return (await get_city(city_id))  # type: ignore[return-value]


async def cities_with_photo_count() -> list[CityWithCount]:
    pool = get_pool()
    rows = await pool.fetch(
        """SELECT c.city_id, c.city_name, c.postal_code,
                  co.country_code, co.country_name,
                  COUNT(p.photo_id) AS photo_count
           FROM city c
           JOIN country co USING (country_code)
           LEFT JOIN photo p ON p.taken_in_city_id = c.city_id
           GROUP BY c.city_id, c.city_name, c.postal_code, co.country_code, co.country_name
           ORDER BY photo_count DESC, c.city_name"""
    )
    return [
        CityWithCount(
            city_id=r["city_id"],
            city_name=r["city_name"],
            postal_code=r["postal_code"],
            country=CountryRead(country_code=r["country_code"], country_name=r["country_name"]),
            photo_count=r["photo_count"],
        )
        for r in rows
    ]
