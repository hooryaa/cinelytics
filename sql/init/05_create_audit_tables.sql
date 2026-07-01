-- Audit schema for observability and quality tracking

CREATE TABLE IF NOT EXISTS audit.pipeline_runs (
    pipeline_run_id UUID PRIMARY KEY,
    dag_id TEXT NOT NULL,
    run_id TEXT NOT NULL,
    source_system TEXT,
    started_at TIMESTAMP NOT NULL,
    completed_at TIMESTAMP,
    duration_seconds NUMERIC(10,2),
    status TEXT NOT NULL,
    records_extracted INTEGER,
    records_loaded INTEGER,
    records_updated INTEGER,
    records_rejected INTEGER,
    error_message TEXT,
    metadata JSONB
);

CREATE TABLE IF NOT EXISTS audit.api_request_metrics (
    id BIGSERIAL PRIMARY KEY,
    source_system TEXT NOT NULL,
    endpoint TEXT NOT NULL,
    status_code INTEGER,
    response_time_ms INTEGER,
    retrieved_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    metadata JSONB
);

CREATE TABLE IF NOT EXISTS audit.data_quality_checks (
    id BIGSERIAL PRIMARY KEY,
    check_name TEXT NOT NULL,
    status TEXT NOT NULL,
    evaluated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    records_checked INTEGER,
    violations INTEGER,
    details JSONB
);
