from __future__ import annotations

from models.location import CityCreate, CityRead, CityWithCount, CountryCreate, CountryRead
from repositories import location_repo


async def list_countries() -> list[CountryRead]:
    return await location_repo.list_countries()


async def create_country(data: CountryCreate) -> CountryRead:
    return await location_repo.create_country(data.country_code, data.country_name)


async def list_cities(country_code: str | None = None) -> list[CityRead]:
    return await location_repo.list_cities(country_code)


async def create_city(data: CityCreate) -> CityRead:
    return await location_repo.create_city(data.country_code, data.city_name, data.postal_code)


async def cities_with_photo_count() -> list[CityWithCount]:
    return await location_repo.cities_with_photo_count()
