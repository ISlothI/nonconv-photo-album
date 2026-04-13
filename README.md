# Photo Album – Nem konvencionális adatbázis alkalmazás

Fotóalbum alkalmazás PostgreSQL + pgvector + CLIP + NiceGUI stackkel.

## Funkciók

- **Felhasználókezelés**: regisztráció, bejelentkezés, vendég mód
- **Képfeltöltés**: automatikus CLIP embedding generálás és zero-shot tag-elés
- **Galéria**: lapozható, szűrhető kép grid (címke, helyszín szerint)
- **Kép részletek**: értékelés (1-5 csillag), hasonló képek megjelenítése (pgvector)
- **Címke böngészés**: címkék képszámmal
- **Helyszín böngészés**: ország → város hierarchia, képszám/település
- **Statisztikák**: top feltöltők, havi feltöltési statisztikák, kategóriánként legjobb képek

## Architektúra

```
┌──────────────┐     ┌──────────────────┐     ┌──────────────────────┐
│  PostgreSQL   │◄────│   app (NiceGUI)  │────►│  clip-service (API)  │
│  + pgvector   │     │   :8080          │     │  :8000               │
└──────────────┘     └──────────────────┘     └──────────────────────┘
```

- **db** – PostgreSQL 16 + pgvector, 7 tábla, 512-dim vektor embedding
- **clip-service** – FastAPI microservice, CLIP ViT-B/32 modell
- **app** – NiceGUI (Python), layered monolith: models → repositories → services → pages

## Gyors indítás

### 1. Seed képek letöltése

```bash
python seed/download_images.py
```

Ez letölt 50 képet a `seed/images/` mappába.

### 2. Docker Compose

```bash
cp .env.example .env
docker compose up --build
```

Az alkalmazás elérhető: **http://localhost:8080**

### Teszt felhasználók

| Felhasználónév | Jelszó |
|---|---|
| anna_foto | password123 |
| bela_photo | password123 |
| csilla_cam | password123 |
| david_lens | password123 |
| eszter_pic | password123 |

## Technológiák

| Komponens | Technológia |
|---|---|
| Adatbázis | PostgreSQL 16 + pgvector |
| Backend | Python 3.11, asyncpg, Pydantic v2 |
| Web UI | NiceGUI |
| CV modell | CLIP ViT-B/32 (openai/clip-vit-base-patch32) |
| CLIP service | FastAPI |
| Konténerizáció | Docker Compose |

## Adatbázis séma

7 entitás: `country`, `city`, `app_user`, `photo`, `tag`, `photo_tag`, `photo_rating`

A séma fájlok: `db/init/02-schema.sql`
