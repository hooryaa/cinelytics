-- Silver layer: cleaned and typed staging entities

CREATE TABLE IF NOT EXISTS staging.movies (
    movie_sk BIGSERIAL PRIMARY KEY,
    tmdb_id INTEGER NOT NULL UNIQUE,
    imdb_id TEXT,
    title TEXT NOT NULL,
    original_title TEXT,
    release_date DATE,
    release_year SMALLINT,
    budget BIGINT,
    revenue BIGINT,
    vote_count INTEGER,
    vote_average NUMERIC(4,2),
    popularity NUMERIC(10,4),
    genres TEXT[],
    production_companies TEXT[],
    production_countries TEXT[],
    language TEXT,
    runtime INTEGER,
    original_language TEXT,
    director TEXT,
    main_cast TEXT[],
    has_financial_data BOOLEAN,
    quality_flags JSONB,
    loaded_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS staging.omdb_ratings (
    rating_sk BIGSERIAL PRIMARY KEY,
    imdb_id TEXT NOT NULL,
    tmdb_id INTEGER,
    imdb_rating NUMERIC(3,1),
    imdb_votes INTEGER,
    metascore SMALLINT,
    rotten_tomatoes_score SMALLINT,
    audience_score SMALLINT,
    awards JSONB,
    loaded_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
