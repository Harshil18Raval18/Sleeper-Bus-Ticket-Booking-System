"""
Booking Service

This service handles booking creation, retrieval, cancellation, and validation.
"""

from typing import List, Optional, Dict, Any
from datetime import datetime, date
from sqlalchemy.orm import Session
from sqlalchemy import and_
from decimal import Decimal
import uuid
import random

from app.models import (
    Booking, Passenger, Station, Seat, Meal, 
    BookingSeat, BookingMeal, SeatReservation
)
from app.database import get_db
from app.cache import get_cache
from app.logging_config import get_logger
from app.utils.validators import (
    validate_email, validate_phone, validate_future_date, validate_station_sequence
)
from app.utils.pricing import calculate_distance_price, calculate_total_amount, calculate_refund_amount
from app.services.seat_service import SeatService

logger = get_logger(__name__)
cache = get_cache()


class BookingValidationError(Exception):
    """Custom exception for booking validation errors"""
    def __init__(self, message: str, field: Optional[str] = None):
        self.message = message
        self.field = field
        super().__init__(self.message)


class BookingService:
    """Service for managing bookings"""
    
    def __init__(self, db: Session):
        """Initialize booking service"""
        self.db = db
        self.seat_service = SeatService(db)
    
    def validate_booking_request(
        self,
        passenger_name: str,
        passenger_email: str,
        passenger_phone: str,
        seat_ids: List[str],
        boarding_station_id: str,
        alighting_station_id: str,
        travel_date: date,
        meal_ids: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Validate booking request"""
        errors = []
        
        if not passenger_name or not passenger_name.strip():
            errors.append({"field": "passenger_name", "message": "Passenger name is required"})
        
        if not passenger_email or not passenger_email.strip():
            errors.append({"field": "passenger_email", "message": "Passenger email is required"})
        elif not validate_email(passenger_email):
            errors.append({"field": "passenger_email", "message": "Invalid email format"})
        
        if not passenger_phone or not passenger_phone.strip():
            errors.append({"field": "passenger_phone", "message": "Passenger phone is required"})
        elif not validate_phone(passenger_phone):
            errors.append({"field": "passenger_phone", "message": "Invalid phone format"})
        
        if not seat_ids or len(seat_ids) == 0:
            errors.append({"field": "seat_ids", "message": "At least one seat must be selected"})
        
        if not boarding_station_id:
            errors.append({"field": "boarding_station_id", "message": "Boarding station is required"})
        
        if not alighting_station_id:
            errors.append({"field": "alighting_station_id", "message": "Alighting station is required"})
        
        if not travel_date:
            errors.append({"field": "travel_date", "message": "Travel date is required"})
        elif not validate_future_date(travel_date):
            errors.append({"field": "travel_date", "message": "Travel date must be in the future"})
        
        boarding_station = self.db.query(Station).filter(Station.station_id == boarding_station_id).first()
        alighting_station = self.db.query(Station).filter(Station.station_id == alighting_station_id).first()
        
        if not boarding_station:
            errors.append({"field": "boarding_station_id", "message": "Boarding station not found"})
        
        if not alighting_station:
            errors.append({"field": "alighting_station_id", "message": "Alighting station not found"})
        
        if boarding_station and alighting_station:
            if not validate_station_sequence(boarding_station.sequence_number, alighting_station.sequence_number):
                errors.append({
                    "field": "stations",
                    "message": "Alighting station must come after boarding station"
                })
        
        if seat_ids:
            available_seats = self.seat_service.get_seat_availability(
                boarding_station_id, alighting_station_id, travel_date
            )
            available_seat_ids = [seat['seat_id'] for seat in available_seats]
            
            for seat_id in seat_ids:
                seat = self.db.query(Seat).filter(Seat.seat_id == seat_id).first()
                if not seat:
                    errors.append({"field": "seat_ids", "message": f"Seat {seat_id} not found"})
                elif seat_id not in available_seat_ids:
                    errors.append({"field": "seat_ids", "message": f"Seat {seat.seat_number} is not available for this segment"})
        
        if meal_ids:
            for meal_id in meal_ids:
                meal = self.db.query(Meal).filter(Meal.meal_id == meal_id).first()
                if not meal:
                    errors.append({"field": "meal_ids", "message": f"Meal {meal_id} not found"})
                elif not meal.available:
                    errors.append({"field": "meal_ids", "message": f"Meal {meal.name} is not available"})
        
        if errors:
            raise BookingValidationError("Validation failed", field=None)
        
        return {
            "valid": True,
            "boarding_station": boarding_station,
            "alighting_station": alighting_station
        }
    
    def create_booking(
        self,
        passenger_name: str,
        passenger_email: str,
        passenger_phone: str,
        seat_ids: List[str],
        boarding_station_id: str,
        alighting_station_id: str,
        travel_date: date,
        meal_selections: Optional[List[Dict[str, Any]]] = None
    ) -> Booking:
        """Create a new booking with transaction support"""
        try:
            self.db.begin_nested()
            
            validation_result = self.validate_booking_request(
                passenger_name, passenger_email, passenger_phone,
                seat_ids, boarding_station_id, alighting_station_id,
                travel_date,
                [m['meal_id'] for m in meal_selections] if meal_selections else None
            )
            
            boarding_station = validation_result['boarding_station']
            alighting_station = validation_result['alighting_station']
            
            passenger = self.db.query(Passenger).filter(Passenger.email == passenger_email).first()
            if not passenger:
                passenger = Passenger(
                    passenger_id=str(uuid.uuid4()),
                    name=passenger_name,
                    email=passenger_email,
                    phone=passenger_phone
                )
                self.db.add(passenger)
                self.db.flush()
            
            seats = self.db.query(Seat).filter(Seat.seat_id.in_(seat_ids)).all()
            distance = alighting_station.distance_from_start - boarding_station.distance_from_start
            
            seat_total = sum([calculate_distance_price(seat.base_price, distance) for seat in seats])
            meal_total = Decimal(0)
            
            if meal_selections:
                for meal_sel in meal_selections:
                    meal = self.db.query(Meal).filter(Meal.meal_id == meal_sel['meal_id']).first()
                    if meal:
                        meal_total += meal.price * meal_sel.get('quantity', 1)
            
            total_amount = seat_total + meal_total
            
            booking_id = str(uuid.uuid4())
            booking = Booking(
                booking_id=booking_id,
                passenger_id=passenger.passenger_id,
                boarding_station_id=boarding_station_id,
                alighting_station_id=alighting_station_id,
                travel_date=travel_date,
                total_amount=total_amount,
                status='pending',
                created_at=datetime.utcnow()
            )
            self.db.add(booking)
            self.db.flush()
            
            for seat_id in seat_ids:
                booking_seat = BookingSeat(
                    booking_id=booking_id,
                    seat_id=seat_id
                )
                self.db.add(booking_seat)
            
            if meal_selections:
                for meal_sel in meal_selections:
                    booking_meal = BookingMeal(
                        booking_id=booking_id,
                        meal_id=meal_sel['meal_id'],
                        quantity=meal_sel.get('quantity', 1)
                    )
                    self.db.add(booking_meal)
            
            payment_success = self.process_payment(booking_id, float(total_amount))
            
            if payment_success:
                booking.status = 'confirmed'
                booking.confirmed_at = datetime.utcnow()
                
                self.db.query(SeatReservation).filter(
                    and_(
                        SeatReservation.seat_id.in_(seat_ids),
                        SeatReservation.travel_date == travel_date,
                        SeatReservation.boarding_station_id == boarding_station_id,
                        SeatReservation.alighting_station_id == alighting_station_id
                    )
                ).delete(synchronize_session=False)
                
                self.db.commit()
                logger.info(f"Booking {booking_id} created and confirmed successfully")
                
                cache_key = f"seat_availability:{travel_date}:{boarding_station_id}:{alighting_station_id}"
                cache.delete(cache_key)
                
                return booking
            else:
                self.db.rollback()
                raise BookingValidationError("Payment processing failed")
                
        except BookingValidationError:
            self.db.rollback()
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error creating booking: {str(e)}")
            raise
    
    def process_payment(self, booking_id: str, amount: float) -> bool:
        """Simulate payment processing"""
        success = random.random() < 0.9
        logger.info(f"Payment for booking {booking_id} amount {amount}: {'SUCCESS' if success else 'FAILED'}")
        return success
    
    def get_booking(self, booking_id: str) -> Optional[Booking]:
        """Get booking by ID"""
        return self.db.query(Booking).filter(Booking.booking_id == booking_id).first()
    
    def get_booking_history(self, passenger_id: str) -> List[Booking]:
        """Get booking history for a passenger"""
        return self.db.query(Booking).filter(
            Booking.passenger_id == passenger_id
        ).order_by(Booking.created_at.desc()).all()
    
    def cancel_booking(self, booking_id: str) -> Dict[str, Any]:
        """Cancel a booking and release seats"""
        try:
            self.db.begin_nested()
            
            booking = self.get_booking(booking_id)
            if not booking:
                raise BookingValidationError("Booking not found")
            
            if booking.status == 'cancelled':
                raise BookingValidationError("Booking is already cancelled")
            
            refund_amount = calculate_refund_amount(
                booking.total_amount,
                booking.travel_date,
                datetime.utcnow().date()
            )
            
            booking.status = 'cancelled'
            booking.cancelled_at = datetime.utcnow()
            
            self.db.commit()
            logger.info(f"Booking {booking_id} cancelled successfully")
            
            cache_key = f"seat_availability:{booking.travel_date}:{booking.boarding_station_id}:{booking.alighting_station_id}"
            cache.delete(cache_key)
            
            return {
                "booking_id": booking_id,
                "status": "cancelled",
                "refund_amount": float(refund_amount),
                "cancelled_at": booking.cancelled_at
            }
            
        except BookingValidationError:
            self.db.rollback()
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error cancelling booking: {str(e)}")
            raise
