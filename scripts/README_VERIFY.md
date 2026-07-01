Verification steps for CINELYTICS

1) Activate the app venv (PowerShell):

```powershell
.\.venv-app\Scripts\Activate.ps1
```

2) Run the basic integration verifier (non-destructive):

```powershell
python scripts/verify_integration.py
```

This checks Postgres connectivity, presence of core `mart.*` tables, confirms the Airflow DAG file and Streamlit Executive Insights page exist, and attempts a dry-run of the `InsightService`.

3) Run DBT verification (in dbt venv or app venv if dbt is installed):

```powershell
powershell -ExecutionPolicy Bypass -File scripts/verify_dbt.ps1
```

4) Run unit tests (from repo root, in app venv):

```powershell
python -m pytest -q tests/unit/test_revenue_analyzer_mart.py
```

5) To run the full Airflow DAG end-to-end, start the Airflow webserver and scheduler in the airflow venv and trigger `cinelytics_pipeline` from the UI or CLI.

Notes:
- The verifier is intentionally non-destructive and conservative. If any checks fail, inspect logs and run `dbt` and `airflow` commands manually to surface errors.
- If your Postgres DB is remote or requires special credentials, ensure `database/repository.py` reads from environment variables or your local connection settings.
