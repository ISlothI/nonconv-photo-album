SET search_path TO photo_album, public;

CREATE INDEX idx_city_country_code
    ON city(country_code);

CREATE INDEX idx_photo_uploaded_by_user_id
    ON photo(uploaded_by_user_id);

CREATE INDEX idx_photo_taken_in_city_id
    ON photo(taken_in_city_id);

CREATE INDEX idx_photo_upload_date
    ON photo(upload_date DESC);

CREATE INDEX idx_photo_rating_photo_id
    ON photo_rating(photo_id);

CREATE INDEX idx_photo_rating_user_id
    ON photo_rating(user_id);

-- pgvector HNSW index for cosine similarity search
CREATE INDEX idx_photo_embedding_hnsw_cosine
    ON photo
    USING hnsw (embedding vector_cosine_ops)
    WHERE embedding IS NOT NULL;
