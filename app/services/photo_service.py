from __future__ import annotations

import os
import uuid
from pathlib import Path

import clip_client
from config import settings
from models.photo import PhotoDetail, PhotoRead
from repositories import photo_repo, rating_repo, tag_repo


async def upload_photo(
    image_bytes: bytes,
    filename: str,
    uploaded_by_user_id: int,
    taken_in_city_id: int | None = None,
) -> PhotoRead:
    ext = Path(filename).suffix or ".jpg"
    unique_name = f"{uuid.uuid4().hex}{ext}"
    dest = os.path.join(settings.upload_dir, unique_name)
    os.makedirs(settings.upload_dir, exist_ok=True)
    with open(dest, "wb") as f:
        f.write(image_bytes)

    embedding = await clip_client.embed_image(image_bytes, filename)
    storage_path = unique_name

    photo_id = await photo_repo.create(
        uploaded_by_user_id=uploaded_by_user_id,
        taken_in_city_id=taken_in_city_id,
        storage_path=storage_path,
        embedding=embedding,
    )

    await auto_tag(photo_id, embedding)

    photo = await photo_repo.get_by_id(photo_id)
    return photo  # type: ignore[return-value]


async def auto_tag(photo_id: int, embedding: list[float]) -> None:
    """Use CLIP zero-shot to assign the most relevant tags."""
    candidate_labels = [
        "landscape", "portrait", "nature", "city", "beach", "mountain",
        "sunset", "sunrise", "night", "snow", "forest", "river", "lake",
        "ocean", "sky", "clouds", "rain", "fog", "flower", "tree",
        "animal", "dog", "cat", "bird", "horse", "wildlife",
        "architecture", "building", "bridge", "castle", "church", "tower",
        "street", "road", "car", "bicycle", "train", "airplane",
        "food", "drink", "coffee", "fruit", "cake",
        "people", "family", "children", "baby", "wedding", "party",
        "sport", "football", "basketball", "swimming", "running",
        "art", "painting", "sculpture", "museum",
        "indoor", "outdoor", "garden", "park", "farm",
        "macro", "closeup", "abstract", "texture", "pattern",
        "black and white", "colorful", "vintage", "modern",
        "travel", "tourism", "monument", "statue",
        "spring", "summer", "autumn", "winter",
        "celebration", "festival", "concert", "dance",
        "workspace", "office", "computer", "book",
    ]
    text_embeddings = await clip_client.embed_texts(candidate_labels)

    import math

    def cosine_sim(a: list[float], b: list[float]) -> float:
        dot = sum(x * y for x, y in zip(a, b))
        na = math.sqrt(sum(x * x for x in a))
        nb = math.sqrt(sum(x * x for x in b))
        return dot / (na * nb) if na and nb else 0.0

    scores = [(label, cosine_sim(embedding, te)) for label, te in zip(candidate_labels, text_embeddings)]
    scores.sort(key=lambda x: x[1], reverse=True)
    top_tags = [label for label, score in scores[:5] if score > 0.15]

    tag_ids: list[int] = []
    for name in top_tags:
        tag = await tag_repo.get_or_create(name)
        tag_ids.append(tag.tag_id)

    if tag_ids:
        await tag_repo.link_photo_tags(photo_id, tag_ids)


async def get_photo_detail(photo_id: int, current_user_id: int | None = None) -> PhotoDetail | None:
    photo = await photo_repo.get_by_id(photo_id)
    if photo is None:
        return None

    similar = await photo_repo.find_similar(photo_id)
    user_rating = None
    if current_user_id:
        user_rating = await rating_repo.get_user_rating(photo_id, current_user_id)

    return PhotoDetail(
        **photo.model_dump(),
        similar_photos=similar,
        user_rating=user_rating,
    )


async def list_photos(
    limit: int = 24,
    offset: int = 0,
    tag_id: int | None = None,
    city_id: int | None = None,
    user_id: int | None = None,
) -> tuple[list[PhotoRead], int]:
    photos = await photo_repo.list_photos(limit=limit, offset=offset, tag_id=tag_id, city_id=city_id, user_id=user_id)
    total = await photo_repo.count_photos(tag_id=tag_id, city_id=city_id, user_id=user_id)
    return photos, total


async def delete_photo(photo_id: int) -> bool:
    return await photo_repo.delete(photo_id)
