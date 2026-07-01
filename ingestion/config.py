from __future__ import annotations

from config.settings import settings

POSTGRES_USER: str = settings.postgres_user
POSTGRES_PASSWORD: str = settings.postgres_password
DATABASE_URL: str = settings.database_url
TMDB_API_KEY: str | None = settings.tmdb_api_key
OMDB_API_KEY: str | None = settings.omdb_api_key
LOG_LEVEL: str = settings.log_level
DEFAULT_BATCH_SIZE: int = settings.default_batch_size
