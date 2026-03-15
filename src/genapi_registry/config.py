"""Application configuration via environment variables."""

from pathlib import Path

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Database
    database_url: str = "postgresql+asyncpg://genapi:genapi@localhost:5555/genapi_registry"

    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_reload: bool = False

    # Data
    data_dir: Path = Path("./data/providers")

    # Logging
    log_level: str = "INFO"

    # App metadata
    app_name: str = "GenAPI Registry"
    app_version: str = "0.1.0"
    app_description: str = "Open-source registry of AI image & video generation APIs"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "case_sensitive": False}


settings = Settings()
