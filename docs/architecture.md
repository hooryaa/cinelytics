# CINELYTICS Architecture

## Package responsibilities

- `config/` - validated runtime settings, environment parsing, and centralized logging.
- `database/` - transactional PostgreSQL repository methods for bronze, staging, and audit tables.
- `quality/` - payload validation, integrity checks, and malformed-data rejection.
- `ingestion/clients/` - reusable TMDB and OMDb HTTP clients with retry and rate-limiting behavior.
- `ingestion/extractors/` - source adapters that convert API payloads into raw ingestion records.
- `ingestion/transformers/` - silver-layer shaping for analytics-ready records.
- `ingestion/loaders/` - repository-backed loaders for bronze persistence.
- `models/` - typed movie domain objects used by the product layer.
- `orchestration/` - future Airflow adapter surface that should remain thin.

## Current execution path

```mermaid
sequenceDiagram
    participant CLI as main.py
    participant TMDB as TMDBClient
    participant OMDb as OMDbClient
    participant Repo as PostgresRepository
    CLI->>TMDB: fetch popular movies
    TMDB-->>CLI: movie payloads
    CLI->>CLI: validate movie input
    alt Enrichment requested
        CLI->>OMDb: request IMDb metadata
        OMDb-->>CLI: OMDb payload
    end
    CLI->>Repo: insert raw movie rows
    CLI->>Repo: upsert staging movie rows
    CLI->>Repo: save audit and API metrics
```

## Data flow

1. TMDB returns popular movies.
2. Each payload is validated and normalized.
3. Validated records are persisted into the bronze layer.
4. Silver-ready rows are produced and upserted into staging tables.
5. Pipeline run status and API metrics are written to audit tables.

## Operational notes

- TMDB credentials are required for the pipeline to run.
- OMDb is optional and only used when an API key is present.
- Database initialization happens automatically before execution.
- Airflow should only orchestrate this pipeline once it is stable, not define the logic itself.
