"""Application configuration loaded from environment variables."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """CurLi backend settings.

    All values have sensible defaults for local development.
    Override via environment variables or a .env file (never committed).
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # General
    curli_env: str = "development"

    # Codeforces
    codeforces_base_url: str = "https://codeforces.com/api"

    # LeetCode
    leetcode_graphql_url: str = "https://leetcode.com/graphql"

    # CodeChef
    codechef_base_url: str = "https://www.codechef.com"

    # HTTP client
    http_timeout_seconds: float = 10.0
    http_user_agent: str = "CurLi/0.1 (https://github.com/0xJustShipIt/CurLi)"

    # CORS
    cors_allow_origins: list[str] = ["*"]

    # Profile cache
    profile_cache_ttl_seconds: float = 300.0
    profile_cache_max_size: int = 512

    # Better Stack (Logs & Deploy Telemetry)
    betterstack_source_token: str | None = None
    betterstack_ingesting_host: str = "in.logs.betterstack.com"
    render_git_commit: str | None = None

    # GitHub App Webhooks
    github_webhook_secret: str | None = None
    github_webhook_max_events: int = 100


settings = Settings()
