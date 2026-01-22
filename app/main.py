"""
Main FastAPI Application

This is the entry point for the Sleeper Bus Booking System API.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.config import settings
from app.logging_config import setup_logging, get_logger
from app.database import init_db, check_db_connection
from app.cache import cache
import os

# Setup logging first
setup_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager for startup and shutdown events
    """
    # Startup
    logger.info(f"Starting {settings.app_name} v{settings.app_version}")
    
    # Initialize database
    try:
        if check_db_connection():
            init_db()
        else:
            logger.error("Database connection failed during startup")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
    
    # Initialize Redis cache
    try:
        cache.connect()
        if cache.check_connection():
            logger.info("Cache connection verified")
    except Exception as e:
        logger.error(f"Failed to connect to Redis cache: {e}")
    
    # Start background jobs
    from app.background_jobs import get_scheduler
    scheduler = get_scheduler()
    await scheduler.start()
    
    logger.info("Application startup complete")
    
    yield
    
    # Shutdown
    logger.info("Shutting down application...")
    
    # Stop background jobs
    await scheduler.stop()
    
    cache.disconnect()
    logger.info("Application shutdown complete")


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="A comprehensive sleeper bus ticket booking system with seat management, "
                "meal ordering, and ML-based booking confirmation predictions",
    lifespan=lifespan,
    debug=settings.debug,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
static_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.get("/")
async def root():
    """Root endpoint - Serve the web UI"""
    static_file = os.path.join(static_dir, "index.html")
    if os.path.exists(static_file):
        return FileResponse(static_file)
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "status": "running",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """
    Health check endpoint
    
    Returns:
        Health status of the application and its dependencies
    """
    db_status = check_db_connection()
    cache_status = cache.check_connection()
    
    return {
        "status": "healthy" if (db_status and cache_status) else "degraded",
        "database": "connected" if db_status else "disconnected",
        "cache": "connected" if cache_status else "disconnected",
    }


# Import and include routers
from app.routes import stations, seats, meals, bookings, predictions
app.include_router(stations.router)
app.include_router(seats.router)
app.include_router(meals.router)
app.include_router(bookings.router)
app.include_router(predictions.router)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )
