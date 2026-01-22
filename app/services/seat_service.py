"""
Seat Management Service

This service handles seat availability, reservations, and segment overlap detection.
"""

from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta, date
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
import uuid

from app.models import Seat, SeatReservation, Booking, BookingSeat, Station
from app.database import get_db
from app.cache import get_cache
from app.logging_config import get_logger

logger = get_logger(__name__)
cache = get_cache()


class SeatService:
    """Service for managing seat availability and reservations"""
    
    def __init__(self, db: Session):
        """
        Initialize seat service
        
        Args:
            db: Database session
        """
        self.db = db
    
    def check_segment_overlap(
        self,
        booking_boarding_seq: int,
        booking_alighting_seq: int,
        query_boarding_seq: int,
        query_alighting_seq: int
    ) -> bool:
        """
        Check if two route segments overlap
        
        Two segments overlap if one starts before the other ends.
        Segment A: [boarding_A, alighting_A)
        Segment B: [boarding_B, alighting_B)
        
        They overlap if: boarding_A < alighting_B AND boarding_B < alighting_A
        
        Args:
            booking_boarding_seq: Boarding station sequence of existing booking
            booking_alighting_seq: Alighting station sequence of existing booking
            query_boarding_seq: Boarding station sequence of query
            query_alighting_seq: Alighting station sequence of query
            
        Returns:
            True if segments overlap, False otherwise
        """
        return (booking_boarding_seq < query_alighting_seq and 
                query_boarding_seq < booking_alighting_seq)
    
    def get_seat_availability(
        self,
        boarding_station_id: str,
        alighting_station_id: str,
        travel_date: date
    ) -> List[Dict[str, Any]]:
        """
        Get available seats for a route segment
        
        A seat is available if:
        1. It has no confirmed booking that overlaps with the query segment
        2. It has no temporary reservation that overlaps with the query segment
        
        Args:
            boarding_station_id: UUID of boarding station
            alighting_station_id: UUID of alighting station
            travel_date: Date of travel
            
        Returns:
            List of available seats with details
        """
        try:
            # Check cache first
            cache_key = f"seat_availability:{travel_date}:{boarding_station_id}:{alighting_station_id}"
            cached_result = cache.get(cache_key)
            if cached_result:
                logger.info(f"Cache hit for seat availability: {cache_key}")
                return cached_result
            
            # Get station sequence numbers
            boarding_station = self.db.query(Station).filter(
                Station.station_id == uuid.UUID(boarding_station_id)
            ).first()
            alighting_station = self.db.query(Station).filter(
                Station.station_id == uuid.UUID(alighting_station_id)
            ).first()
            
            if not boarding_station or not alighting_station:
                logger.error("Invalid station IDs provided")
                return []
            
            query_boarding_seq = boarding_station.sequence_number
            query_alighting_seq = alighting_station.sequence_number
            
            # Get all seats
            all_seats = self.db.query(Seat).all()
            
            # Get all confirmed bookings for this date
            confirmed_bookings = self.db.query(Booking).filter(
                Booking.travel_date == travel_date,
                Booking.status == 'confirmed'
            ).all()
            
            # Get all active temporary reservations (not expired)
            now = datetime.utcnow()
            active_reservations = self.db.query(SeatReservation).filter(
                SeatReservation.travel_date == travel_date,
                SeatReservation.expires_at > now
            ).all()
            
            # Build sets of unavailable seat IDs
            unavailable_seat_ids = set()
            
            # Check bookings for overlaps
            for booking in confirmed_bookings:
                booking_boarding = self.db.query(Station).filter(
                    Station.station_id == booking.boarding_station_id
                ).first()
                booking_alighting = self.db.query(Station).filter(
                    Station.station_id == booking.alighting_station_id
                ).first()
                
                if self.check_segment_overlap(
                    booking_boarding.sequence_number,
                    booking_alighting.sequence_number,
                    query_boarding_seq,
                    query_alighting_seq
                ):
                    # This booking overlaps, mark all its seats as unavailable
                    for booking_seat in booking.booking_seats:
                        unavailable_seat_ids.add(booking_seat.seat_id)
            
            # Check reservations for overlaps
            for reservation in active_reservations:
                reservation_boarding = self.db.query(Station).filter(
                    Station.station_id == reservation.boarding_station_id
                ).first()
                reservation_alighting = self.db.query(Station).filter(
                    Station.station_id == reservation.alighting_station_id
                ).first()
                
                if self.check_segment_overlap(
                    reservation_boarding.sequence_number,
                    reservation_alighting.sequence_number,
                    query_boarding_seq,
                    query_alighting_seq
                ):
                    unavailable_seat_ids.add(reservation.seat_id)
            
            # Calculate distance for pricing
            distance = alighting_station.distance_from_start - boarding_station.distance_from_start
            
            # Build available seats list with UNIFORM pricing
            # All seats have the same price based on distance only
            available_seats = []
            for seat in all_seats:
                if seat.seat_id not in unavailable_seat_ids:
                    # Calculate price: ₹2.25 per km (₹225 per 100km)
                    price_per_km = 2.25
                    price = distance * price_per_km
                    # Ensure minimum price
                    final_price = max(100.0, price)  # Minimum ₹100
                    
                    available_seats.append({
                        'seat_id': str(seat.seat_id),
                        'seat_number': seat.seat_number,
                        'position': seat.position,
                        'base_price': float(seat.base_price),
                        'price': round(final_price, 2),  # Same price for all seats
                        'status': 'available'
                    })
            
            # Cache the result for 60 seconds
            cache.set(cache_key, available_seats, ttl=60)
            
            logger.info(f"Found {len(available_seats)} available seats for segment")
            return available_seats
            
        except Exception as e:
            logger.error(f"Error checking seat availability: {e}")
            raise
    
    def create_temporary_reservation(
        self,
        seat_ids: List[str],
        boarding_station_id: str,
        alighting_station_id: str,
        travel_date: date,
        expiry_minutes: int = 10
    ) -> Dict[str, Any]:
        """
        Create temporary seat reservations
        
        Args:
            seat_ids: List of seat UUIDs to reserve
            boarding_station_id: UUID of boarding station
            alighting_station_id: UUID of alighting station
            travel_date: Date of travel
            expiry_minutes: Minutes until reservation expires (default 10)
            
        Returns:
            Reservation details including reservation_id and expiry time
        """
        try:
            # Check if seats are available
            available_seats = self.get_seat_availability(
                boarding_station_id,
                alighting_station_id,
                travel_date
            )
            
            available_seat_ids = {seat['seat_id'] for seat in available_seats}
            
            # Validate all requested seats are available
            for seat_id in seat_ids:
                if seat_id not in available_seat_ids:
                    raise ValueError(f"Seat {seat_id} is not available for this segment")
            
            # Create reservations
            expires_at = datetime.utcnow() + timedelta(minutes=expiry_minutes)
            reservation_ids = []
            
            for seat_id in seat_ids:
                reservation = SeatReservation(
                    seat_id=uuid.UUID(seat_id),
                    travel_date=travel_date,
                    boarding_station_id=uuid.UUID(boarding_station_id),
                    alighting_station_id=uuid.UUID(alighting_station_id),
                    expires_at=expires_at
                )
                self.db.add(reservation)
                reservation_ids.append(str(reservation.reservation_id))
            
            self.db.commit()
            
            # Invalidate cache for this segment
            cache_key = f"seat_availability:{travel_date}:{boarding_station_id}:{alighting_station_id}"
            cache.delete(cache_key)
            
            logger.info(f"Created {len(reservation_ids)} temporary reservations")
            
            return {
                'reservation_ids': reservation_ids,
                'seat_ids': seat_ids,
                'expires_at': expires_at.isoformat(),
                'expiry_minutes': expiry_minutes
            }
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error creating temporary reservation: {e}")
            raise
    
    def cancel_reservation(self, reservation_id: str) -> bool:
        """
        Cancel a temporary reservation
        
        Args:
            reservation_id: UUID of reservation to cancel
            
        Returns:
            True if successful, False otherwise
        """
        try:
            reservation = self.db.query(SeatReservation).filter(
                SeatReservation.reservation_id == uuid.UUID(reservation_id)
            ).first()
            
            if not reservation:
                logger.warning(f"Reservation {reservation_id} not found")
                return False
            
            # Store details for cache invalidation
            travel_date = reservation.travel_date
            boarding_station_id = str(reservation.boarding_station_id)
            alighting_station_id = str(reservation.alighting_station_id)
            
            # Delete reservation
            self.db.delete(reservation)
            self.db.commit()
            
            # Invalidate cache
            cache_key = f"seat_availability:{travel_date}:{boarding_station_id}:{alighting_station_id}"
            cache.delete(cache_key)
            
            logger.info(f"Cancelled reservation {reservation_id}")
            return True
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error cancelling reservation: {e}")
            return False
    
    def cleanup_expired_reservations(self) -> int:
        """
        Clean up expired temporary reservations
        
        This should be called periodically (e.g., every minute) by a background job
        
        Returns:
            Number of reservations cleaned up
        """
        try:
            now = datetime.utcnow()
            
            # Find expired reservations
            expired_reservations = self.db.query(SeatReservation).filter(
                SeatReservation.expires_at <= now
            ).all()
            
            count = len(expired_reservations)
            
            if count > 0:
                # Collect cache keys to invalidate
                cache_keys = set()
                for reservation in expired_reservations:
                    cache_key = f"seat_availability:{reservation.travel_date}:{reservation.boarding_station_id}:{reservation.alighting_station_id}"
                    cache_keys.add(cache_key)
                
                # Delete expired reservations
                self.db.query(SeatReservation).filter(
                    SeatReservation.expires_at <= now
                ).delete(synchronize_session=False)
                
                self.db.commit()
                
                # Invalidate caches
                for cache_key in cache_keys:
                    cache.delete(cache_key)
                
                logger.info(f"Cleaned up {count} expired reservations")
            
            return count
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error cleaning up expired reservations: {e}")
            return 0
    
    def get_all_seats(self) -> List[Dict[str, Any]]:
        """
        Get all seats in the system
        
        Returns:
            List of all seats with details
        """
        try:
            seats = self.db.query(Seat).all()
            return [
                {
                    'seat_id': str(seat.seat_id),
                    'seat_number': seat.seat_number,
                    'position': seat.position,
                    'base_price': float(seat.base_price)
                }
                for seat in seats
            ]
        except Exception as e:
            logger.error(f"Error getting all seats: {e}")
            raise


def get_seat_service(db: Session) -> SeatService:
    """
    Get seat service instance
    
    Args:
        db: Database session
        
    Returns:
        SeatService instance
    """
    return SeatService(db)
