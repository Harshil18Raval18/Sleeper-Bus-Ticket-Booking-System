"""
Simplified configuration for running without PostgreSQL and Redis
Uses SQLite for database and in-memory cache
"""
import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Database configuration - Use SQLite
DATABASE_URL = f"sqlite:///{BASE_DIR}/sleeper_bus.db"
DATABASE_ECHO = False

# Redis configuration - Disabled for simple mode
REDIS_ENABLED = False
REDIS_HOST = "localhost"
REDIS_PORT = 6379
REDIS_DB = 0

# Application configuration
APP_NAME = "Sleeper Bus Booking System"
APP_VERSION = "1.0.0"
DEBUG = True
LOG_LEVEL = "INFO"

# API configuration
API_PREFIX = "/api"
CORS_ORIGINS = ["*"]

# Seat reservation configuration
SEAT_RESERVATION_TIMEOUT_MINUTES = 10

# Cache configuration
CACHE_TTL_SECONDS = 60

# ML Model configuration
MODEL_PATH = str(BASE_DIR / "ml_models" / "booking_predictor.joblib")
DATASET_PATH = str(BASE_DIR / "data" / "historical_bookings.csv")

# Payment configuration
PAYMENT_SUCCESS_RATE = 0.9
