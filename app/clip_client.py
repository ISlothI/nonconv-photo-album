from __future__ import annotations

import httpx

from config import settings

_client: httpx.AsyncClient | None = None


async def get_client() -> httpx.AsyncClient:
    global _client
    if _client is None or _client.is_closed:
        _client = httpx.AsyncClient(
            base_url=settings.clip_service_url,
            timeout=60.0,
        )
    return _client


async def close_client() -> None:
    global _client
    if _client and not _client.is_closed:
        await _client.aclose()
        _client = None


async def embed_image(image_bytes: bytes, filename: str = "image.jpg") -> list[float]:
    """Send an image to the CLIP service and return a 512-dim embedding."""
    client = await get_client()
    resp = await client.post(
        "/embed-image",
        files={"file": (filename, image_bytes, "image/jpeg")},
    )
    resp.raise_for_status()
    return resp.json()["embedding"]


async def embed_texts(texts: list[str]) -> list[list[float]]:
    """Send texts to the CLIP service and return 512-dim embeddings."""
    client = await get_client()
    resp = await client.post("/embed-texts", json={"texts": texts})
    resp.raise_for_status()
    return resp.json()["embeddings"]
