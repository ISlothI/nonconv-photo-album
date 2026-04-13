CREATE SCHEMA IF NOT EXISTS photo_album;
SET search_path TO photo_album, public;

-- ========== Domain types ==========
CREATE DOMAIN iso_country_code AS char(2)
    CHECK (VALUE ~ '^[A-Z]{2}$');

CREATE DOMAIN email_address AS text
    CHECK (VALUE ~* '^[A-Z0-9._%+\-]+@[A-Z0-9.\-]+\.[A-Z]{2,}$');

CREATE DOMAIN rating_1_5 AS smallint
    CHECK (VALUE BETWEEN 1 AND 5);

-- ========== 1. country ==========
CREATE TABLE country (
    country_code iso_country_code PRIMARY KEY,
    country_name text NOT NULL UNIQUE
);

-- ========== 2. city ==========
CREATE TABLE city (
    city_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    country_code iso_country_code NOT NULL,
    city_name text NOT NULL,
    postal_code text NOT NULL,

    CONSTRAINT fk_city_country
        FOREIGN KEY (country_code)
        REFERENCES country(country_code)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,

    CONSTRAINT uq_city_country_name_postal
        UNIQUE (country_code, city_name, postal_code)
);

-- ========== 3. app_user ==========
CREATE TABLE app_user (
    user_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    username text NOT NULL UNIQUE,
    email email_address NOT NULL UNIQUE,
    password_hash text NOT NULL
);

-- ========== 4. photo ==========
CREATE TABLE photo (
    photo_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    uploaded_by_user_id bigint NOT NULL,
    taken_in_city_id bigint,
    storage_path text NOT NULL UNIQUE,
    upload_date timestamptz NOT NULL DEFAULT now(),
    embedding vector(512),

    CONSTRAINT fk_photo_uploader
        FOREIGN KEY (uploaded_by_user_id)
        REFERENCES app_user(user_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,

    CONSTRAINT fk_photo_city
        FOREIGN KEY (taken_in_city_id)
        REFERENCES city(city_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

-- ========== 5. tag ==========
CREATE TABLE tag (
    tag_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    tag_name text NOT NULL UNIQUE,
    embedding vector(512)
);

-- ========== 6. photo_tag ==========
CREATE TABLE photo_tag (
    photo_id bigint NOT NULL,
    tag_id bigint NOT NULL,

    CONSTRAINT pk_photo_tag
        PRIMARY KEY (photo_id, tag_id),

    CONSTRAINT fk_photo_tag_photo
        FOREIGN KEY (photo_id)
        REFERENCES photo(photo_id)
        ON DELETE CASCADE,

    CONSTRAINT fk_photo_tag_tag
        FOREIGN KEY (tag_id)
        REFERENCES tag(tag_id)
        ON DELETE CASCADE
);

-- ========== 7. photo_rating ==========
CREATE TABLE photo_rating (
    rating_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    photo_id bigint NOT NULL,
    user_id bigint NOT NULL,
    rating rating_1_5 NOT NULL,
    rated_at timestamptz NOT NULL DEFAULT now(),

    CONSTRAINT fk_rating_photo
        FOREIGN KEY (photo_id)
        REFERENCES photo(photo_id)
        ON DELETE CASCADE,

    CONSTRAINT fk_rating_user
        FOREIGN KEY (user_id)
        REFERENCES app_user(user_id)
        ON DELETE CASCADE,

    CONSTRAINT uq_one_rating_per_user_photo
        UNIQUE (photo_id, user_id)
);
