"""
Cache Connection and Management

This module handles cache connections with support for both Redis and in-memory cache.
In simple mode (without Redis), uses an in-memory dictionary cache.
"""

from typing import Optional, Any, Dict
import json
import os
from datetime import datetime, timedelta
from app.logging_config import get_logger

logger = get_logger(__name__)


class InMemoryCache:
    """Simple in-memory cache for development without Redis"""
    
    def __init__(self):
        self._cache: Dict[str, tuple[Any, Optional[datetime]]] = {}
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        if key in self._cache:
            value, expiry = self._cache[key]
            if expiry is None or datetime.now() < expiry:
                return value
            else:
                del self._cache[key]
        return None
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Set value in cache with optional TTL"""
        expiry = datetime.now() + timedelta(seconds=ttl) if ttl else None
        self._cache[key] = (value, expiry)
        return True
    
    def delete(self, key: str) -> bool:
        """Delete key from cache"""
        if key in self._cache:
            del self._cache[key]
        return True
    
    def delete_pattern(self, pattern: str) -> int:
        """Delete all keys matching a pattern"""
        pattern = pattern.replace('*', '')
        keys_to_delete = [k for k in self._cache.keys() if pattern in k]
        for key in keys_to_delete:
            del self._cache[key]
        return len(keys_to_delete)
    
    def exists(self, key: str) -> bool:
        """Check if key exists in cache"""
        return key in self._cache
    
    def check_connection(self) -> bool:
        """Check if cache is working"""
        return True
    
    def connect(self) -> None:
        """Initialize cache"""
        logger.info("In-memory cache initialized")
    
    def disconnect(self) -> None:
        """Cleanup cache"""
        self._cache.clear()


class RedisCache:
    """Redis cache manager with connection pooling"""
    
    def __init__(self):
        """Initialize Redis connection pool"""
        import redis
        from redis.connection import ConnectionPool
        
        # Import settings
        if os.getenv('USE_SIMPLE_CONFIG') == '1':
            from app.config_simple import REDIS_HOST, REDIS_PORT, REDIS_DB
            redis_host = REDIS_HOST
            redis_port = REDIS_PORT
            redis_db = REDIS_DB
            redis_password = None
        else:
            from app.config import settings
            redis_host = settings.redis_host
            redis_port = settings.redis_port
            redis_db = settings.redis_db
            redis_password = settings.redis_password if hasattr(settings, 'redis_password') else None
        
        self.pool: Optional[ConnectionPool] = None
        self.client: Optional[redis.Redis] = None
        
        try:
            # Create connection pool
            self.pool = ConnectionPool(
                host=redis_host,
                port=redis_port,
                db=redis_db,
                password=redis_password if redis_password else None,
                decode_responses=True,
                max_connections=20,
                socket_connect_timeout=5,
                socket_timeout=5,
            )
            
            # Create Redis client
            self.client = redis.Redis(connection_pool=self.pool)
        except Exception as e:
            logger.warning(f"Redis not available: {e}")
            self.client = None
    
    def connect(self) -> None:
        """Establish Redis connection"""
        if self.client:
            try:
                self.client.ping()
                logger.info("Redis connection established successfully")
            except Exception as e:
                logger.error(f"Failed to connect to Redis: {e}")
                raise
    
    def disconnect(self) -> None:
        """Close Redis connection"""
        if self.client:
            self.client.close()
            logger.info("Redis connection closed")
        if self.pool:
            self.pool.disconnect()
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        if not self.client:
            return None
        try:
            value = self.client.get(key)
            if value:
                try:
                    return json.loads(value)
                except json.JSONDecodeError:
                    return value
            return None
        except Exception as e:
            logger.error(f"Error getting key '{key}' from cache: {e}")
            return None
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Set value in cache with optional TTL"""
        if not self.client:
            return False
        try:
            if not isinstance(value, str):
                value = json.dumps(value)
            
            if ttl:
                self.client.setex(key, ttl, value)
            else:
                self.client.set(key, value)
            return True
        except Exception as e:
            logger.error(f"Error setting key '{key}' in cache: {e}")
            return False
    
    def delete(self, key: str) -> bool:
        """Delete key from cache"""
        if not self.client:
            return False
        try:
            self.client.delete(key)
            return True
        except Exception as e:
            logger.error(f"Error deleting key '{key}' from cache: {e}")
            return False
    
    def delete_pattern(self, pattern: str) -> int:
        """Delete all keys matching a pattern"""
        if not self.client:
            return 0
        try:
            keys = self.client.keys(pattern)
            if keys:
                return self.client.delete(*keys)
            return 0
        except Exception as e:
            logger.error(f"Error deleting pattern '{pattern}' from cache: {e}")
            return 0
    
    def exists(self, key: str) -> bool:
        """Check if key exists in cache"""
        if not self.client:
            return False
        try:
            return bool(self.client.exists(key))
        except Exception as e:
            logger.error(f"Error checking existence of key '{key}': {e}")
            return False
    
    def check_connection(self) -> bool:
        """Check if Redis connection is working"""
        if not self.client:
            return False
        try:
            self.client.ping()
            return True
        except Exception as e:
            logger.error(f"Redis connection check failed: {e}")
            return False


# Determine which cache to use
if os.getenv('USE_SIMPLE_CONFIG') == '1':
    cache = InMemoryCache()
    logger.info("Using in-memory cache (simple mode)")
else:
    try:
        cache = RedisCache()
        logger.info("Using Redis cache")
    except Exception as e:
        logger.warning(f"Redis not available, falling back to in-memory cache: {e}")
        cache = InMemoryCache()


def get_cache():
    """Get the global cache instance"""
    return cache
