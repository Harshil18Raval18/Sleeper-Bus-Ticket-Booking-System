"""
Background Jobs for Sleeper Bus Booking System

This module handles scheduled background tasks such as cleaning up expired reservations.
"""

import asyncio
from datetime import datetime
from typing import Optional
from app.database import SessionLocal
from app.services.seat_service import SeatService
from app.logging_config import get_logger

logger = get_logger(__name__)


class BackgroundJobScheduler:
    """Scheduler for background jobs"""
    
    def __init__(self):
        """Initialize the background job scheduler"""
        self.running = False
        self.cleanup_task: Optional[asyncio.Task] = None
    
    async def cleanup_expired_reservations_job(self):
        """
        Background job to clean up expired seat reservations
        
        Runs every 60 seconds to check for and remove expired reservations.
        """
        logger.info("Starting expired reservations cleanup job")
        
        while self.running:
            try:
                # Create a new database session for this job
                db = SessionLocal()
                try:
                    seat_service = SeatService(db)
                    count = seat_service.cleanup_expired_reservations()
                    
                    if count > 0:
                        logger.info(f"Cleaned up {count} expired reservations at {datetime.utcnow()}")
                    
                finally:
                    db.close()
                
            except Exception as e:
                logger.error(f"Error in cleanup job: {e}")
            
            # Wait 60 seconds before next run
            await asyncio.sleep(60)
        
        logger.info("Stopped expired reservations cleanup job")
    
    async def start(self):
        """Start all background jobs"""
        if self.running:
            logger.warning("Background jobs already running")
            return
        
        self.running = True
        
        # Start cleanup job
        self.cleanup_task = asyncio.create_task(self.cleanup_expired_reservations_job())
        
        logger.info("All background jobs started")
    
    async def stop(self):
        """Stop all background jobs"""
        if not self.running:
            return
        
        self.running = False
        
        # Cancel cleanup task
        if self.cleanup_task:
            self.cleanup_task.cancel()
            try:
                await self.cleanup_task
            except asyncio.CancelledError:
                pass
        
        logger.info("All background jobs stopped")


# Global scheduler instance
scheduler = BackgroundJobScheduler()


def get_scheduler() -> BackgroundJobScheduler:
    """
    Get the global scheduler instance
    
    Returns:
        BackgroundJobScheduler instance
    """
    return scheduler
