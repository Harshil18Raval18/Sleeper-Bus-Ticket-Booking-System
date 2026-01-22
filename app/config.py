"""
Application Configuration Management

This module handles all configuration settings using pydantic-settings
for type-safe environment variable management.
"""

from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )
    
    # Database Configuration
    database_url: str = Field(
        default="postgresql://postgres:password@localhost:5432/sleeper_bus_booking",
        description="PostgreSQL database connection URL"
    )
    database_echo: bool = Field(
        default=False,
        description="Enable SQLAlchemy query logging"
    )
    
    # Redis Configuration
    redis_host: str = Field(default="localhost", description="Redis server host")
    redis_port: int = Field(default=6379, description="Redis server port")
    redis_db: int = Field(default=0, description="Redis database number")
    redis_password: str = Field(default="", description="Redis password")
    
    # Application Configuration
    app_name: str = Field(
        default="Sleeper Bus Booking System",
        description="Application name"
    )
    app_version: str = Field(default="1.0.0", description="Application version")
    debug: bool = Field(default=False, description="Debug mode")
    log_level: str = Field(default="INFO", description="Logging level")
    
    # API Configuration
    api_prefix: str = Field(default="/api", description="API route prefix")
    cors_origins: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:8000"],
        description="Allowed CORS origins"
    )
    
    # Seat Reservation Configuration
    seat_reservation_timeout_minutes: int = Field(
        default=10,
        description="Temporary seat reservation timeout in minutes"
    )
    
    # Cache Configuration
    cache_ttl_seconds: int = Field(
        default=60,
        description="Cache time-to-live in seconds"
    )
    
    # ML Model Configuration
    model_path: str = Field(
        default="ml_models/booking_predictor.joblib",
        description="Path to trained ML model"
    )
    dataset_path: str = Field(
        default="data/historical_bookings.csv",
        description="Path to historical bookings dataset"
    )
    
    # Payment Configuration (Mock)
    payment_success_rate: float = Field(
        default=0.9,
        description="Mock payment success rate (0.0 to 1.0)"
    )


# Global settings instance
settings = Settings()
