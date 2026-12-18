from functools import lru_cache
from typing import Literal
from urllib.parse import urlsplit

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from psycopg.conninfo import conninfo_to_dict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore", hide_input_in_errors=True)

    database_url: str = Field(default="", repr=False)
    admin_token: str = Field(default="", repr=False)
    posthog_key: str = Field(default="", repr=False)
    posthog_host: str = "https://eu.i.posthog.com"
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"
    app_env: Literal["development", "test", "preview", "production"] = "development"
    internal_anonymous_ids: str = ""
    frontend_url: str = "http://localhost:3000"
    public_api_url: str = "http://localhost:8000"
    session_days: int = Field(default=30, ge=1, le=90)
    google_client_id: str = ""
    google_client_secret: str = Field(default="", repr=False)
    google_redirect_uri: str = "http://localhost:3000/service/api/account/google/callback"
    google_sender_redirect_uri: str = "http://localhost:3000/service/api/admin/email/google/callback"
    token_encryption_key: str = Field(default="", repr=False)
    google_api_key: str = Field(default="", repr=False)
    gemini_model: str = ""
    gemini_free_tier_confirmed: bool = False
    ai_daily_requests: int = Field(default=15, ge=0, le=1000)
    ai_daily_tokens: int = Field(default=100000, ge=0, le=10000000)
    ai_requests_per_minute: int = Field(default=2, ge=1, le=60)
    ai_max_input_chars: int = Field(default=12000, ge=1000, le=20000)
    ai_max_output_tokens: int = Field(default=2500, ge=100, le=4000)
    source_max_listings: int = Field(default=10, ge=1, le=50)
    discovery_interval_seconds: int = Field(default=7200, ge=3600, le=86400)
    source_stale_days: int = Field(default=14, ge=2, le=90)
    semantic_candidates: int = Field(default=3, ge=0, le=10)
    cv_max_bytes: int = Field(default=5242880, ge=1024, le=5242880)
    cv_parse_timeout_seconds: int = Field(default=15, ge=3, le=30)
    worker_lease_seconds: int = Field(default=600, ge=120, le=1800)
    worker_scan_seconds: int = Field(default=300, ge=30, le=3600)
    worker_max_jobs: int = Field(default=30, ge=1, le=100)
    email_transport: Literal["disabled", "smtp", "gmail"] = "disabled"
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_username: str = Field(default="", repr=False)
    smtp_password: str = Field(default="", repr=False)
    smtp_ssl: bool = False
    email_from: str = Field(default="", repr=False)
    email_daily_limit: int = Field(default=20, ge=1, le=100)
    test_email_recipient: str = Field(default="", repr=False)

    @model_validator(mode="after")
    def production_configuration(self):
        if self.app_env != "production":
            return self
        try:
            database = conninfo_to_dict(self.database_url)
        except Exception:
            raise ValueError("Invalid production database configuration") from None
        if not database.get("host") or database.get("sslmode") not in ("require", "verify-ca", "verify-full"):
            raise ValueError("Production DATABASE_URL must specify a hosted database and TLS")
        if len(self.admin_token) < 32 or self.admin_token.lower().startswith(("replace", "changeme", "example")):
            raise ValueError("Production ADMIN_TOKEN must be a random secret of at least 32 characters")
        for origin in self.cors_origin_list:
            parsed = urlsplit(origin)
            if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment or parsed.path not in ("", "/"):
                raise ValueError("Production service origins must be HTTPS origins without credentials or paths")
        if not self.cors_origin_list:
            raise ValueError("Production CORS_ORIGINS must name the frontend HTTPS origin")
        if not self.posthog_key or any(c.isspace() for c in self.posthog_key):
            raise ValueError("Production POSTHOG_KEY must be the exact one-line project ingestion key")
        if self.posthog_host not in ("https://eu.i.posthog.com", "https://us.i.posthog.com"):
            raise ValueError("POSTHOG_HOST must use the configured project region")
        for value in (self.frontend_url, self.public_api_url):
            origin = urlsplit(value)
            if origin.scheme != "https" or not origin.hostname or origin.username or origin.password or origin.query or origin.fragment or origin.path not in ("", "/"):
                raise ValueError("Production FRONTEND_URL and PUBLIC_API_URL must be HTTPS origins")
        return self

    def analytics_context(self, anonymous_id: str) -> dict:
        internal_ids = {value.strip() for value in self.internal_anonymous_ids.split(",") if value.strip()}
        return {"environment": self.app_env, "is_internal": anonymous_id in internal_ids}

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip().rstrip("/") for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
