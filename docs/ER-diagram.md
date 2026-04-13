# E-K diagram – Photo Album

## Egyedek és tulajdonságok

### 1. country
- **country_code** (PK, ISO alpha-2, char(2))
- country_name (UNIQUE)

### 2. city
- **city_id** (PK, auto)
- country_code (FK → country)
- city_name
- postal_code
- UNIQUE(country_code, city_name, postal_code)

### 3. app_user
- **user_id** (PK, auto)
- username (UNIQUE)
- email (UNIQUE, validált)
- password_hash

### 4. photo
- **photo_id** (PK, auto)
- uploaded_by_user_id (FK → app_user)
- taken_in_city_id (FK → city)
- storage_path (UNIQUE)
- upload_date
- embedding (vector(512), pgvector)

### 5. tag
- **tag_id** (PK, auto)
- tag_name (UNIQUE)

### 6. photo_tag (kapcsolótábla)
- **photo_id** (PK, FK → photo)
- **tag_id** (PK, FK → tag)

### 7. photo_rating
- **rating_id** (PK, auto)
- photo_id (FK → photo)
- user_id (FK → app_user)
- rating (1-5)
- rated_at
- UNIQUE(photo_id, user_id)

## Kapcsolatok

```
country  1 ──── N  city
                       │
                       │ N
                       ▼
app_user 1 ──── N  photo  N ──── M  tag
                       │              (photo_tag)
                       │ 1
                       ▼
               photo_rating
                  N ▲
                    │
                    1
               app_user
```

- **country → city**: Egy országhoz több város tartozik (1:N)
- **app_user → photo**: Egy felhasználó több képet tölthet fel (1:N)
- **city → photo**: Egy városban több kép készülhet (1:N)
- **photo ↔ tag**: Egy képhez több címke, egy címkéhez több kép (M:N, photo_tag-en keresztül)
- **photo → photo_rating**: Egy képet többen értékelhetnek (1:N)
- **app_user → photo_rating**: Egy felhasználó több képet értékelhet (1:N)
- Egy felhasználó egy képet csak egyszer értékelhet (UNIQUE constraint)

## Nem konvencionális elem

- **pgvector extension**: A `photo.embedding` mező `vector(512)` típusú, ami a CLIP ViT-B/32 modell
  által generált kép embedding. HNSW index cosine similarity kereséshez.
- Felhasználási területek:
  - Hasonló képek keresése (vektoros hasonlóság)
  - Automatikus címkézés (zero-shot CLIP classification)
