Write-Host 'Starting CINELYTICS demo prerequisites...'
Write-Host 'Make sure .env is copied from .env.example and values are configured.'

docker-compose up -d
Write-Host 'Waiting for Postgres initialization...'
Start-Sleep -Seconds 15

docker-compose run --rm airflow-init
Write-Host 'Demo stack started. Open http://localhost:8080 for Airflow and http://localhost:8501 for Streamlit.'
