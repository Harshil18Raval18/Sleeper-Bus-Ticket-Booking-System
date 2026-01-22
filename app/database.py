"""
Database Connection and Session Management

This module handles PostgreSQL database connections using SQLAlchemy
with proper session management and connection pooling.
"""

from typing import Generator
from sqlalchemy import create_engine, event
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import Pool
import os

# Check if we're using simple config
if os.getenv('USE_SIMPLE_CONFIG') == '1':
    from app.config_simple import DATABASE_URL, DATABASE_ECHO
    database_url = DATABASE_URL
    database_echo = DATABASE_ECHO
else:
    from app.config import settings
    database_url = settings.database_url
    database_echo = settings.database_echo

from app.logging_config import get_logger

logger = get_logger(__name__)

# Create SQLAlchemy engine with connection pooling
# For SQLite, use different settings
if database_url.startswith('sqlite'):
    engine = create_engine(
        database_url,
        echo=database_echo,
        connect_args={"check_same_thread": False}  # Needed for SQLite
    )
else:
    engine = create_engine(
        database_url,
        echo=database_echo,
        pool_pre_ping=True,  # Verify connections before using
        pool_size=10,        # Number of connections to maintain
        max_overflow=20,     # Additional connections when pool is full
    )

# Create session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Base class for ORM models
Base = declarative_base()


# Event listener for connection pool checkout
@event.listens_for(Pool, "checkout")
def receive_checkout(dbapi_conn, connection_record, connection_proxy):
    """Log database connection checkout events"""
    logger.debug("Database connection checked out from pool")


@event.listens_for(Pool, "checkin")
def receive_checkin(dbapi_conn, connection_record):
    """Log database connection checkin events"""
    logger.debug("Database connection returned to pool")


def get_db() -> Generator[Session, None, None]:
    """
    Dependency function to get database session
    
    Yields:
        Database session
        
    Usage:
        @app.get("/items")
        def read_items(db: Session = Depends(get_db)):
            return db.query(Item).all()
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """
    Initialize database by creating all tables
    
    This should be called on application startup
    """
    logger.info("Initializing database...")
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        raise


def check_db_connection() -> bool:
    """
    Check if database connection is working
    
    Returns:
        True if connection is successful, False otherwise
    """
    try:
        from sqlalchemy import text
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        logger.info("Database connection successful")
        return True
    except Exception as e:
        logger.error(f"Database connection failed: {e}")
        return False
