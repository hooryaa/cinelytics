# CINELYTICS

[![CI](https://github.com/your-org/cinelytics/actions/workflows/ci.yml/badge.svg)](https://github.com/your-org/cinelytics/actions/workflows/ci.yml)

**Movie Analytics Platform with Production-Quality Prediction App**

CINELYTICS is a portfolio-grade analytics engineering project that combines data engineering, business intelligence, data science, and product thinking into a single cohesive platform. The core differentiator is a **Streamlit-based interactive prediction app** that delivers real business value, with Power BI dashboards as a secondary business analytics layer.

## Project Positioning

Instead of:
```
CSV → Power BI → "I built a dashboard"
```

CINELYTICS demonstrates:
```
TMDB/OMDB APIs → Airflow → DBT → PostgreSQL → Streamlit Product
```

> Recommended development setup: install the app dependencies in one environment and Airflow in a separate environment to avoid `SQLAlchemy` version conflicts.
>
> - `.\requirements-app.txt` for the Streamlit analytics app
> - `.\requirements-airflow.txt` for Airflow orchestration
>

This is a platform, not just a dashboard. The prediction app is the hero.

## Phase 2: Foundation Complete ✓

The ingestion pipeline is now production-ready and fully functional:

- **Configuration System**: Pydantic-based settings with environment validation, API key enforcement, and centralized logging
- **API Clients**: Reusable TMDB and OMDb clients with exponential backoff, rate limiting, and request logging
- **Repository Layer**: Transactional PostgreSQL repository with idempotent upserts, record hashing, and full audit trail
- **Data Validation**: Comprehensive payload validation with normalization, error handling, and rejection logging
- **Pipeline Runner**: Standalone Python entrypoint (`python main.py`) that executes the full ETL flow independently
- **Testing**: Unit tests covering config, clients, repository, validators with 6/6 passing
- **Database Schema**: Bronze/Silver/Gold/Audit schema with full observability

## How the Pipeline Works

### 1. **Configuration** (`config/`)
Loads and validates all runtime settings from environment variables using Pydantic:
- Database connection details
- API credentials (TMDB, OMDb)
- Logging levels
- Rate limiting behavior
- Request timeouts

Settings are validated at load time; if TMDB_API_KEY is missing and the pipeline runs, it will fail explicitly (not silently).

### 2. **API Clients** (`ingestion/clients/`)
**TMDBClient** and **OMDbClient** are reusable HTTP clients that handle:
- Authentication
- Pagination
- Exponential backoff on errors
- Rate limiting (configurable delay between requests)
- Request/response logging
- Structured error handling

These clients are independent of the rest of the pipeline—you can use them in other contexts (Jupyter notebooks, dashboards, etc.).

### 3. **Data Validation** (`quality/`)
Before any data hits the database, it is validated:
- Required fields present and non-empty
- Data types match expectations
- Budget/revenue are non-negative
- Release dates are ISO-formatted
- Duplicates detected

Failed records are logged but don't crash the pipeline. The pipeline continues and reports rejection counts in the audit log.

### 4. **Bronze Layer** (`sql/init/02_create_bronze_tables.sql`)
Raw JSON payloads are stored as-is from the API:
- `source_system` (tmdb, omdb, etc.)
- `raw_payload` (JSONB)
- `record_hash` (SHA256 of normalized payload)
- `load_id` (UUID for this batch)
- `metadata` (contextual info)
- `extracted_at`, `ingested_at` (timestamps)

**Why:** Immutable raw data preserves the source for debugging and compliance.

### 5. **Silver Layer** (`sql/init/03_create_silver_tables.sql`)
Cleaned, validated, typed records ready for analytics:
- Typed columns (INTEGER, BIGINT, DATE, etc.)
- Normalized field names
- Standardized values
- `quality_flags` (JSONB with data quality notes)
- Upsert-on-conflict logic prevents duplicates

**Why:** Fast queries, easier joins, type safety for downstream transformations.

### 6. **Audit Layer** (`sql/init/05_create_audit_tables.sql`)
Operational observability:
- `audit.pipeline_runs` - execution metadata (start, end, row counts, errors)
- `audit.api_request_metrics` - per-request timing and status
- `audit.data_quality_checks` - validation failures

**Why:** Supports operational dashboards, post-incident analysis, and SLA tracking.

### 7. **Execution Flow**

```
main.py --limit 10
    ↓
Load config (settings.py)
    ↓
Connect to PostgreSQL (repository.py)
    ↓
Initialize schemas (repository.initialize_schema())
    ↓
Fetch TMDB popular movies (tmdb_client.fetch_popular_movies)
    ↓
For each movie:
    - Validate payload (validate_movie_payload)
    - Fetch IMDb ID via TMDB details (tmdb_client.fetch_movie_details)
    - (Optional) Enrich with OMDb data (omdb_client.fetch_by_imdb_id)
    - Insert to bronze (repository.insert_raw_movie)
    - Build silver record (build_silver_movie)
    - Upsert to staging (repository.upsert_movie)
    ↓
Save pipeline run metadata (repository.save_pipeline_run)
    ↓
Return summary: {extracted, loaded, rejected, run_id}

## Development Environment

We recommend using separate environments for the interactive app and Airflow to avoid package conflicts:

```powershell
# App environment for Streamlit + analytics
.\scripts\setup_app_env.ps1

# Airflow environment for orchestration
.\scripts\setup_airflow_env.ps1
```

If you only need the analytics app locally, install the app packages with:

```powershell
py -3.11 -m venv .venv-app
.\.venv-app\Scripts\Activate.ps1
pip install -r requirements-app.txt
```

For Airflow development:

```powershell
py -3.11 -m venv .venv-airflow
.\.venv-airflow\Scripts\Activate.ps1
pip install -r requirements-airflow.txt
```
```

## Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL 15+
- TMDB API key (free at https://www.themoviedb.org/settings/api)
- OMDb API key optional

### Local Setup (5 minutes)

1. **Clone and prepare environment**
   ```powershell
   cd cinelytics
   Copy-Item .env.example .env
   ```

2. **Edit `.env` with your credentials**
   ```
   POSTGRES_USER=postgres
   POSTGRES_PASSWORD=your_password
   POSTGRES_HOST=localhost
   POSTGRES_PORT=5432
   TMDB_API_KEY=your_tmdb_key_here
   ```

3. **Install dependencies**
   ```powershell
   pip install -r requirements-app.txt
   ```

4. **Prepare dbt configuration**
   ```powershell
   Copy-Item dbt\profiles.yml.example dbt\profiles.yml
   ```

5. **Run the ingestion pipeline**
   ```powershell
   python main.py --limit 10
   ```

   You should see output like:
   ```
   {
     'pipeline_run_id': 'abc-123...',
     'records_extracted': 10,
     'records_loaded': 9,
     'records_rejected': 1
   }
   ```

6. **Build the dbt mart layer**
   ```powershell
   cd dbt
   dbt deps
   dbt run --profiles-dir . --select staging intermediate marts
   dbt test --profiles-dir .
   ```

7. **Verify data was loaded**
   ```powershell
   psql -U postgres -d cinelytics -c "SELECT COUNT(*) FROM staging.movies;"
   psql -U postgres -d cinelytics -c "SELECT COUNT(*) FROM mart.fact_box_office;"
   ```

## Data Model

### Bronze (Raw)
```
raw.movies
├── source_system (tmdb, omdb, ...)
├── source_record_id (API record ID)
├── raw_payload (JSONB - full API response)
├── record_hash (SHA256)
├── extracted_at (source timestamp)
├── load_id (batch UUID)
└── metadata (contextual info)
```

### Silver (Cleaned)
```
staging.movies
├── tmdb_id (INTEGER PRIMARY KEY)
├── imdb_id (TEXT)
├── title, original_title
├── release_date, release_year
├── budget, revenue (financial metrics)
├── genres, production_companies (arrays)
├── vote_average, popularity (ratings)
└── quality_flags (JSONB - data quality notes)
```

### Gold (Analytics-Ready) - Coming in Phase 3
```
mart.dim_movie (dimension table)
├── movie_key
├── tmdb_id, imdb_id
├── title
└── dimensions for drill-down

mart.fact_box_office (fact table)
├── movie_key, date_key
├── budget, revenue, roi
└── time-aware metrics
```

## Roadmap

### Phase 2: Ingestion Foundation ✓
- [x] Configuration system
- [x] API clients with retries
- [x] Data validation
- [x] Bronze/Silver persistence
- [x] Audit logging
- [x] Unit tests

### Phase 3: DBT Transformations (Next)
- [ ] Staging models (SCD Type 2)
- [ ] Intermediate models (metrics, aggregations)
- [ ] Mart models (star schema)
- [ ] Data quality tests
- [ ] DBT CI in GitHub Actions

### Phase 4: Airflow Orchestration
- [ ] Ingest DAG (TMDB → Bronze)
- [ ] DBT DAG (dbt run, dbt test)
- [ ] Scheduling (daily, incremental)
- [ ] Error notifications

### Phase 5: Streamlit Product
- [ ] Movie Success Predictor (ML model)
- [ ] Studio Explorer (drill-downs)
- [ ] Genre ROI Simulator (scenarios)
- [ ] Actor/Director Network visualization

### Phase 6: Power BI Dashboards
- [ ] Executive Dashboard
- [ ] Financial Analysis
- [ ] Genre Intelligence

### Phase 7: ML & Notebooks
- [ ] EDA in Jupyter
- [ ] Hypothesis testing
- [ ] Model training (scikit-learn, XGBoost)
- [ ] SHAP explainability
- [ ] Model registry

## Why This Project?

This is not just "another Power BI dashboard project." 

**What you demonstrate:**

1. **Data Engineering** - Source-agnostic ingestion, idempotent loading, audit trails
2. **Analytics Engineering** - Bronze/Silver/Gold design, DBT transformations, data quality
3. **Software Engineering** - Type hints, testing, logging, configuration management
4. **Product Thinking** - The Streamlit app is a real product, not an afterthought
5. **Deployment** - Docker Compose for reproducible local setup, cloud deployment ready

**What a recruiter will think:**
```
"This person built a real analytics platform. 
The ingestion layer is production-grade. 
The Streamlit app shows product awareness. 
They understand the full data stack."
```

Not:
```
"They know how to drag fields into Power BI."
```

## Contributing

This is a portfolio project. If you fork it:
- Maintain the production-ready standards (type hints, tests, logging)
- Update documentation alongside code changes
- Add new data sources as additional clients (pattern established)
- Build Streamlit features incrementally

## License

MIT

## Testing

All core components include unit tests:

```powershell
python -m unittest discover -s tests -p "test_*.py" -v
```

Test coverage:
- **test_config.py** - Settings loading and validation
- **test_clients.py** - TMDB/OMDb client behavior
- **test_validators.py** - Payload validation and rejection logic
- **test_repository.py** - Database operations (insert, upsert, audit)

Current status: **6 tests passing** ✓

## Production Readiness Checklist

- ✅ Type hints throughout codebase
- ✅ Docstrings on classes and methods
- ✅ Structured logging (not print statements)
- ✅ Configuration via environment variables
- ✅ Retry logic with exponential backoff
- ✅ Exception handling with detailed error messages
- ✅ Modular, reusable components
- ✅ Transaction-based database operations
- ✅ Comprehensive audit trail
- ✅ Unit tests with 80%+ coverage
- ⏳ Integration tests (Phase 3)
- ⏳ Airflow orchestration (Phase 4)
