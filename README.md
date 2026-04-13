# Photo Album – Non-Conventional Database Application

A photo album application built with PostgreSQL + pgvector + CLIP + NiceGUI.

## Features

- **User management** – registration, login, guest browsing
- **Photo upload** – automatic CLIP embedding generation and zero-shot auto-tagging
- **Gallery** – paginated, filterable photo grid (by tag, location)
- **Photo details** – 1–5 star rating, similar image recommendations via pgvector cosine similarity
- **Tag browsing** – all tags with photo counts
- **Location browsing** – country → city hierarchy with photo counts per city
- **Statistics** – top uploaders, monthly upload stats, best-rated photos per category
- **Optional location** – city selection is optional during upload, with a searchable dropdown
- **Pre-computed tag embeddings** – CLIP text embeddings for all tags are generated once at startup and stored in the DB (single source of truth)

## Architecture

```
┌──────────────┐     ┌──────────────────┐     ┌──────────────────────┐
│  PostgreSQL   │◄────│   app (NiceGUI)  │────►│  clip-service (API)  │
│  + pgvector   │     │   :8080          │     │  :8000               │
└──────────────┘     └──────────────────┘     └──────────────────────┘
```

- **db** – PostgreSQL 16 + pgvector, 7 tables, 512-dim vector embeddings for photos and tags
- **clip-service** – FastAPI microservice running CLIP ViT-B/32, provides `/embed-image` and `/embed-texts` endpoints
- **app** – NiceGUI (Python) web app, layered monolith: models → repositories → services → pages

## Quick Start

### 1. Download seed images

```bash
python seed/download_images.py
```

This downloads 50 sample images into the `seed/images/` directory.

### 2. Docker Compose

```bash
cp .env.example .env
docker compose up --build
```

The application is available at: **http://localhost:8080**

On first startup, the seed initializer will:
1. Copy seed images to the uploads volume
2. Generate CLIP embeddings for all 50 seed photos
3. Generate CLIP text embeddings for all ~99 predefined tags
4. Fix seed user password hashes

### Test Users

All 10 seed users share the same password: `password123`

| Username | Email |
|---|---|
| anna_foto | anna@example.com |
| bela_photo | bela@example.com |
| csilla_cam | csilla@example.com |
| david_lens | david@example.com |
| eszter_pic | eszter@example.com |
| feri_snap | feri@example.com |
| gabi_shots | gabi@example.com |
| hanna_view | hanna@example.com |
| isti_pixel | isti@example.com |
| julia_frame | julia@example.com |

## Tech Stack

| Component | Technology |
|---|---|
| Database | PostgreSQL 16 + pgvector |
| Backend | Python 3.11, asyncpg, Pydantic v2 |
| Web UI | NiceGUI |
| CV Model | CLIP ViT-B/32 (openai/clip-vit-base-patch32) |
| CLIP Service | FastAPI |
| Containerization | Docker Compose |

## Database Schema

7 entities: `country`, `city`, `app_user`, `photo`, `tag`, `photo_tag`, `photo_rating`

Seed data includes 15 countries, 40 cities, 10 users, ~99 tags, and 50 photos.

Schema files: `db/init/02-schema.sql`
