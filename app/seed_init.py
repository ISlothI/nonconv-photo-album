"""On first startup, copy seed images to uploads and generate CLIP embeddings.

Run after DB and clip-service are ready.
"""

from __future__ import annotations

import asyncio
import glob
import os
import shutil

import asyncpg
import httpx

from config import settings


SEED_DIR = "/seed/images"


async def run_seed() -> None:
    if not os.path.isdir(SEED_DIR):
        print("[seed_init] No seed directory found, skipping.")
        return

    pool = await asyncpg.create_pool(
        dsn=settings.dsn,
        server_settings={"search_path": "photo_album,public"},
    )

    row = await pool.fetchrow("SELECT COUNT(*) AS cnt FROM photo WHERE embedding IS NOT NULL")
    if row["cnt"] > 0:
        print(f"[seed_init] {row['cnt']} photos already have embeddings, skipping seed.")
        await pool.close()
        return

    # Fix seed user passwords with proper bcrypt hashes
    import bcrypt
    correct_hash = bcrypt.hashpw(b"password123", bcrypt.gensalt()).decode()
    await pool.execute(
        "UPDATE app_user SET password_hash = $1 WHERE password_hash LIKE '$2b$12$LJ3m4%'",
        correct_hash,
    )
    print("[seed_init] Seed user passwords updated.")

    os.makedirs(settings.upload_dir, exist_ok=True)

    seed_files = sorted(glob.glob(os.path.join(SEED_DIR, "seed_*.jpg")))
    if not seed_files:
        print("[seed_init] No seed images found.")
        await pool.close()
        return

    print(f"[seed_init] Found {len(seed_files)} seed images. Copying and generating embeddings...")

    async with httpx.AsyncClient(base_url=settings.clip_service_url, timeout=120.0) as client:
        for filepath in seed_files:
            filename = os.path.basename(filepath)
            dest = os.path.join(settings.upload_dir, filename)
            if not os.path.exists(dest):
                shutil.copy2(filepath, dest)

            with open(filepath, "rb") as f:
                image_bytes = f.read()

            try:
                resp = await client.post(
                    "/embed-image",
                    files={"file": (filename, image_bytes, "image/jpeg")},
                )
                resp.raise_for_status()
                embedding = resp.json()["embedding"]
            except Exception as e:
                print(f"[seed_init] Failed to embed {filename}: {e}")
                continue

            emb_str = "[" + ",".join(str(v) for v in embedding) + "]"
            await pool.execute(
                "UPDATE photo SET embedding = $1::vector WHERE storage_path = $2",
                emb_str,
                filename,
            )
            print(f"[seed_init] ✓ {filename}")

    # Generate CLIP embeddings for all tags that don't have one yet
    tag_rows = await pool.fetch("SELECT tag_id, tag_name FROM tag WHERE embedding IS NULL")
    if tag_rows:
        tag_names = [r["tag_name"] for r in tag_rows]
        print(f"[seed_init] Generating embeddings for {len(tag_names)} tags...")
        async with httpx.AsyncClient(base_url=settings.clip_service_url, timeout=120.0) as client:
            try:
                resp = await client.post("/embed-texts", json={"texts": tag_names})
                resp.raise_for_status()
                tag_embeddings = resp.json()["embeddings"]
                for row, emb in zip(tag_rows, tag_embeddings):
                    emb_str = "[" + ",".join(str(v) for v in emb) + "]"
                    await pool.execute(
                        "UPDATE tag SET embedding = $1::vector WHERE tag_id = $2",
                        emb_str,
                        row["tag_id"],
                    )
                print(f"[seed_init] ✓ {len(tag_names)} tag embeddings saved.")
            except Exception as e:
                print(f"[seed_init] Failed to generate tag embeddings: {e}")

    await pool.close()
    print("[seed_init] Seed initialization complete.")


if __name__ == "__main__":
    asyncio.run(run_seed())
