"""Centralized configuration loaded from .env."""

from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime config. Reads from .env at project root."""

    # MiMo
    mimo_api_key: str = "sk-placeholder"
    mimo_model: str = "mimo-pro"
    mimo_base_url: str = "https://platform.xiaomimimo.com/v1"

    # Pipeline
    enable_tokopedia: bool = True
    enable_shopee: bool = True
    max_listings_per_source: int = 10

    # Pricing
    default_hpp_ratio: float = 0.4

    # IO
    output_dir: str = "./out"

    # LLM defaults
    request_timeout: float = 60.0
    temperature: float = 0.4

    # Optional integrations
    whapi_token: str | None = None

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


settings = Settings()
