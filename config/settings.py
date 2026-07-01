from __future__ import annotations

from pydantic import AliasChoices, Field, ValidationInfo, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    postgres_user: str = Field(default='postgres', validation_alias=AliasChoices('POSTGRES_USER', 'postgres_user'))
    postgres_password: str = Field(default='changeme', validation_alias=AliasChoices('POSTGRES_PASSWORD', 'postgres_password'))
    postgres_host: str = Field(default='localhost', validation_alias=AliasChoices('POSTGRES_HOST', 'postgres_host'))
    postgres_port: int = Field(default=5432, validation_alias=AliasChoices('POSTGRES_PORT', 'postgres_port'))
    postgres_db: str = Field(default='cinelytics', validation_alias=AliasChoices('POSTGRES_DB', 'postgres_db'))
    database_url: str | None = Field(default=None, validation_alias=AliasChoices('DATABASE_URL', 'database_url'))
    allow_localhost_fallback: bool = Field(default=False, validation_alias=AliasChoices('ALLOW_LOCALHOST_FALLBACK', 'allow_localhost_fallback'))
    tmdb_api_key: str = Field(default='', validation_alias=AliasChoices('TMDB_API_KEY', 'tmdb_api_key'))
    omdb_api_key: str | None = Field(default=None, validation_alias=AliasChoices('OMDB_API_KEY', 'omdb_api_key'))
    log_level: str = Field(default='INFO', validation_alias=AliasChoices('LOG_LEVEL', 'log_level'))
    default_batch_size: int = Field(default=100, validation_alias=AliasChoices('DEFAULT_BATCH_SIZE', 'default_batch_size'))
    tmdb_base_url: str = Field(default='https://api.themoviedb.org/3', validation_alias=AliasChoices('TMDB_BASE_URL', 'tmdb_base_url'))
    omdb_base_url: str = Field(default='http://www.omdbapi.com/', validation_alias=AliasChoices('OMDB_BASE_URL', 'omdb_base_url'))
    request_timeout_seconds: int = Field(default=15, validation_alias=AliasChoices('REQUEST_TIMEOUT_SECONDS', 'request_timeout_seconds'))
    max_retries: int = Field(default=3, validation_alias=AliasChoices('MAX_RETRIES', 'max_retries'))
    rate_limit_delay_seconds: float = Field(default=0.25, validation_alias=AliasChoices('RATE_LIMIT_DELAY_SECONDS', 'rate_limit_delay_seconds'))
    require_api_keys: bool = Field(default=False, validation_alias=AliasChoices('REQUIRE_API_KEYS', 'require_api_keys'))

    model_config = SettingsConfigDict(env_file='.env', extra='ignore', case_sensitive=False)

    @field_validator('log_level')
    @classmethod
    def validate_log_level(cls, value: str) -> str:
        return value.upper()

    @field_validator('tmdb_api_key', 'omdb_api_key')
    @classmethod
    def strip_optional_string(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return value.strip() or None

    @model_validator(mode='after')
    def validate_credentials(self) -> 'Settings':
        if self.require_api_keys and not self.tmdb_api_key:
            raise ValueError('TMDB_API_KEY is required to run the ingestion pipeline.')
        if self.database_url is None:
            self.database_url = (
                f"postgresql://{self.postgres_user}:{self.postgres_password}@"
                f"{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
            )
        return self


settings = Settings()


def get_settings(require_api_keys: bool = False) -> Settings:
    if require_api_keys:
        return Settings(require_api_keys=True)
    return settings
