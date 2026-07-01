-- Bronze layer: raw JSON payloads with source metadata and checksums

CREATE TABLE IF NOT EXISTS raw.movies (
    id BIGSERIAL PRIMARY KEY,
    source_system TEXT NOT NULL,
    source_record_id TEXT NOT NULL,
    raw_payload JSONB NOT NULL,
    record_hash TEXT NOT NULL,
    extracted_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ingested_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP,
    load_id UUID,
    batch_id UUID,
    metadata JSONB,
    UNIQUE(source_system, source_record_id)
);

CREATE TABLE IF NOT EXISTS raw.omdb_ratings (
    id BIGSERIAL PRIMARY KEY,
    source_system TEXT NOT NULL,
    source_record_id TEXT NOT NULL,
    raw_payload JSONB NOT NULL,
    record_hash TEXT NOT NULL,
    extracted_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ingested_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP,
    load_id UUID,
    batch_id UUID,
    metadata JSONB,
    UNIQUE(source_system, source_record_id)
);
