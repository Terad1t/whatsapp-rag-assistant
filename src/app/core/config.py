"""Application settings and environment configuration."""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
	"""Application settings loaded from environment variables and .env files."""

	model_config = SettingsConfigDict(
		env_file=".env",
		env_file_encoding="utf-8",
		extra="ignore",
	)

	openai_api_key: str = Field(..., description="OpenAI API key")
	meta_access_token: str = Field(..., description="Meta Cloud API access token")
	meta_verify_token: str = Field(..., description="Meta webhook verification token")
	meta_phone_number_id: str = Field(..., description="Meta phone number ID")
	meta_app_secret: str = Field(default="", description="Meta app secret used for webhook signature validation")
	chroma_persist_directory: str = Field(
		default="./.chroma",
		description="Local path for ChromaDB persistence",
	)
	log_level: str = Field(default="INFO", description="Application log level")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
	"""Return the cached application settings instance."""

	return Settings()


settings = get_settings()
