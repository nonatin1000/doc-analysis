from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    openrouter_api_key: str
    openrouter_http_referer: str = ""
    openrouter_x_title: str = "IA Devs - Document Q&A"

    openrouter_model: str = "google/gemini-2.5-flash-lite-preview-09-2025"
    temperature: float = 0.7

    @property
    def models(self) -> list[str]:
        return [self.openrouter_model]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
