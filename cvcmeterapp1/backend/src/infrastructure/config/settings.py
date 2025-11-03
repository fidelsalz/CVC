"""
Application Settings

Central configuration management for all layers.

Usage:
    from infrastructure.config.settings import Settings

    settings = Settings()
    db_url = settings.database_url
    log_level = settings.log_level
"""

import os
from pathlib import Path
from typing import Optional


class Settings:
    """
    Application settings from environment and .env files.

    Attributes:
        database_url: PostgreSQL connection string
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        app_name: Application name
        debug: Debug mode enabled
    """

    def __init__(self):
        """Initialize settings from environment"""
        self.app_name = os.getenv("APP_NAME", "CVC Meter App")
        self.debug = os.getenv("DEBUG", "false").lower() == "true"
        self.log_level = os.getenv("LOG_LEVEL", "INFO")
        self.database_url = os.getenv("DATABASE_URL", "postgresql://localhost/meter_db")
        self.redis_url = os.getenv("REDIS_URL", "redis://localhost:6379")

    def __repr__(self) -> str:
        return (
            f"Settings(app_name={self.app_name}, debug={self.debug}, "
            f"log_level={self.log_level}, database_url=***)"
        )


# Global settings instance
_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """Get or create the global settings instance"""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings
