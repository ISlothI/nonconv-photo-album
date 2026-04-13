from __future__ import annotations

from pydantic import BaseModel


class CountryCreate(BaseModel):
    country_code: str
    country_name: str


class CountryRead(BaseModel):
    country_code: str
    country_name: str


class CityCreate(BaseModel):
    country_code: str
    city_name: str
    postal_code: str


class CityRead(BaseModel):
    city_id: int
    city_name: str
    postal_code: str
    country: CountryRead


class CityWithCount(CityRead):
    photo_count: int
