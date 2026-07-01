from __future__ import annotations

from dataclasses import dataclass

from config.settings import settings


@dataclass(frozen=True)
class DatabaseSettings:
    user: str
    password: str
    host: str
    port: int
    dbname: str
    url: str
    allow_localhost_fallback: bool


database = DatabaseSettings(
    user=settings.postgres_user,
    password=settings.postgres_password,
    host=settings.postgres_host,
    port=settings.postgres_port,
    dbname=settings.postgres_db,
    url=settings.database_url,
    allow_localhost_fallback=settings.allow_localhost_fallback,
)
