"""
Booking API Routes

Endpoints for booking creation, retrieval, and cancellation.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.schemas.booking_schemas import (
    CreateBookingRequest, CreateBookingResponse, BookingDetailResponse,
    BookingHistoryResponse, CancelBookingResponse,
    BookingSeatInfo, BookingMealInfo
)
from app.services.booking_service import BookingService, BookingValidationError
from app.models import Booking, Seat, Meal, Station, Passenger
from app.logging_config import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/bookings", tags=["bookings"])


@router.post("", response_model=CreateBookingResponse, status_code=status.HTTP_201_CREATED)
def create_booking(
    request: CreateBookingRequest,
    db: Session = Depends(get_db)
):
    """
    Create a new booking
    
    This endpoint:
    1. Validates all booking inputs
    2. Checks seat availability
    3. Creates booking with transaction support
    4. Simulates payment processing
    5. Confirms booking if payment succeeds
    
    Args:
        request: Booking creation request
        db: Database session
        
    Returns:
        Booking confirmation details
        
    Raises:
        400: Validation error or payment failure
        409: Seat not available (conflict)
        500: Server error
    """
    try:
        booking_service = BookingService(db)
        
        # Convert meal selections to dict format
        meal_selections = None
        if request.meal_selections:
            meal_selections = [
                {"meal_id": m.meal_id, "quantity": m.quantity}
                for m in request.meal_selections
            ]
        
        # Create booking
        booking = booking_service.create_booking(
            passenger_name=request.passenger_info.name,
            passenger_email=request.passenger_info.email,
            passenger_phone=request.passenger_info.phone,
            seat_ids=request.seat_ids,
            boarding_station_id=request.boarding_station_id,
            alighting_station_id=request.alighting_station_id,
            travel_date=request.travel_date,
            meal_selections=meal_selections
        )
        
        # Build response
        passenger = db.query(Passenger).filter(Passenger.passenger_id == booking.passenger_id).first()
        boarding_station = db.query(Station).filter(Station.station_id == booking.boarding_station_id).first()
        alighting_station = db.query(Station).filter(Station.station_id == booking.alighting_station_id).first()
        
        # Get seat details
        seats_info = []
        for booking_seat in booking.booking_seats:
            seat = db.query(Seat).filter(Seat.seat_id == booking_seat.seat_id).first()
            distance = alighting_station.distance_from_start - boarding_station.distance_from_start
            price = float(seat.base_price * distance / 100)
            seats_info.append(BookingSeatInfo(
                seat_id=str(seat.seat_id),
                seat_number=seat.seat_number,
                position=seat.position,
                price=price
            ))
        
        # Get meal details
        meals_info = []
        for booking_meal in booking.booking_meals:
            meal = db.query(Meal).filter(Meal.meal_id == booking_meal.meal_id).first()
            meals_info.append(BookingMealInfo(
                meal_id=str(meal.meal_id),
                name=meal.name,
                quantity=booking_meal.quantity,
                price=float(meal.price),
                total_price=float(meal.price * booking_meal.quantity)
            ))
        
        return CreateBookingResponse(
            booking_id=str(booking.booking_id),
            passenger_name=passenger.name,
            passenger_email=passenger.email,
            seats=seats_info,
            boarding_station_name=boarding_station.name,
            alighting_station_name=alighting_station.name,
            travel_date=booking.travel_date,
            meals=meals_info,
            total_amount=float(booking.total_amount),
            status=booking.status,
            created_at=booking.created_at,
            confirmed_at=booking.confirmed_at,
            message="Booking created and confirmed successfully"
        )
        
    except BookingValidationError as e:
        logger.error(f"Booking validation error: {e.message}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "VALIDATION_ERROR", "message": e.message}
        )
    except Exception as e:
        import traceback
        logger.error(f"Error creating booking: {str(e)}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "SERVER_ERROR", "message": "Failed to create booking"}
        )


@router.get("/{booking_id}", response_model=BookingDetailResponse)
def get_booking(
    booking_id: str,
    db: Session = Depends(get_db)
):
    """
    Get booking details by ID
    
    Args:
        booking_id: UUID of booking
        db: Database session
        
    Returns:
        Booking details
        
    Raises:
        404: Booking not found
    """
    try:
        booking_service = BookingService(db)
        booking = booking_service.get_booking(booking_id)
        
        if not booking:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "NOT_FOUND", "message": "Booking not found"}
            )
        
        # Build response
        passenger = db.query(Passenger).filter(Passenger.passenger_id == booking.passenger_id).first()
        boarding_station = db.query(Station).filter(Station.station_id == booking.boarding_station_id).first()
        alighting_station = db.query(Station).filter(Station.station_id == booking.alighting_station_id).first()
        
        # Get seat details
        seats_info = []
        for booking_seat in booking.booking_seats:
            seat = db.query(Seat).filter(Seat.seat_id == booking_seat.seat_id).first()
            distance = alighting_station.distance_from_start - boarding_station.distance_from_start
            price = float(seat.base_price * distance / 100)
            seats_info.append(BookingSeatInfo(
                seat_id=str(seat.seat_id),
                seat_number=seat.seat_number,
                position=seat.position,
                price=price
            ))
        
        # Get meal details
        meals_info = []
        for booking_meal in booking.booking_meals:
            meal = db.query(Meal).filter(Meal.meal_id == booking_meal.meal_id).first()
            meals_info.append(BookingMealInfo(
                meal_id=str(meal.meal_id),
                name=meal.name,
                quantity=booking_meal.quantity,
                price=float(meal.price),
                total_price=float(meal.price * booking_meal.quantity)
            ))
        
        return BookingDetailResponse(
            booking_id=booking.booking_id,
            passenger_id=passenger.passenger_id,
            passenger_name=passenger.name,
            passenger_email=passenger.email,
            passenger_phone=passenger.phone,
            seats=seats_info,
            boarding_station_id=boarding_station.station_id,
            boarding_station_name=boarding_station.name,
            alighting_station_id=alighting_station.station_id,
            alighting_station_name=alighting_station.name,
            travel_date=booking.travel_date,
            meals=meals_info,
            total_amount=float(booking.total_amount),
            status=booking.status,
            created_at=booking.created_at,
            confirmed_at=booking.confirmed_at,
            cancelled_at=booking.cancelled_at
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving booking: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "SERVER_ERROR", "message": "Failed to retrieve booking"}
        )


@router.get("/history/{passenger_id}", response_model=BookingHistoryResponse)
def get_booking_history(
    passenger_id: str,
    db: Session = Depends(get_db)
):
    """
    Get booking history for a passenger
    
    Args:
        passenger_id: UUID of passenger
        db: Database session
        
    Returns:
        List of bookings for the passenger
    """
    try:
        booking_service = BookingService(db)
        bookings = booking_service.get_booking_history(passenger_id)
        
        bookings_list = []
        for booking in bookings:
            passenger = db.query(Passenger).filter(Passenger.passenger_id == booking.passenger_id).first()
            boarding_station = db.query(Station).filter(Station.station_id == booking.boarding_station_id).first()
            alighting_station = db.query(Station).filter(Station.station_id == booking.alighting_station_id).first()
            
            # Get seat details
            seats_info = []
            for booking_seat in booking.booking_seats:
                seat = db.query(Seat).filter(Seat.seat_id == booking_seat.seat_id).first()
                distance = alighting_station.distance_from_start - boarding_station.distance_from_start
                price = float(seat.base_price * distance / 100)
                seats_info.append(BookingSeatInfo(
                    seat_id=str(seat.seat_id),
                    seat_number=seat.seat_number,
                    position=seat.position,
                    price=price
                ))
            
            # Get meal details
            meals_info = []
            for booking_meal in booking.booking_meals:
                meal = db.query(Meal).filter(Meal.meal_id == booking_meal.meal_id).first()
                meals_info.append(BookingMealInfo(
                    meal_id=str(meal.meal_id),
                    name=meal.name,
                    quantity=booking_meal.quantity,
                    price=float(meal.price),
                    total_price=float(meal.price * booking_meal.quantity)
                ))
            
            bookings_list.append(BookingDetailResponse(
                booking_id=booking.booking_id,
                passenger_id=passenger.passenger_id,
                passenger_name=passenger.name,
                passenger_email=passenger.email,
                passenger_phone=passenger.phone,
                seats=seats_info,
                boarding_station_id=boarding_station.station_id,
                boarding_station_name=boarding_station.name,
                alighting_station_id=alighting_station.station_id,
                alighting_station_name=alighting_station.name,
                travel_date=booking.travel_date,
                meals=meals_info,
                total_amount=float(booking.total_amount),
                status=booking.status,
                created_at=booking.created_at,
                confirmed_at=booking.confirmed_at,
                cancelled_at=booking.cancelled_at
            ))
        
        return BookingHistoryResponse(
            bookings=bookings_list,
            total_count=len(bookings_list)
        )
        
    except Exception as e:
        logger.error(f"Error retrieving booking history: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "SERVER_ERROR", "message": "Failed to retrieve booking history"}
        )


@router.delete("/{booking_id}", response_model=CancelBookingResponse)
def cancel_booking(
    booking_id: str,
    db: Session = Depends(get_db)
):
    """
    Cancel a booking
    
    This endpoint:
    1. Validates booking exists and is not already cancelled
    2. Calculates refund amount based on cancellation policy
    3. Updates booking status to cancelled
    4. Releases seats for the segment
    
    Args:
        booking_id: UUID of booking
        db: Database session
        
    Returns:
        Cancellation confirmation with refund amount
        
    Raises:
        404: Booking not found
        400: Booking already cancelled
    """
    try:
        booking_service = BookingService(db)
        result = booking_service.cancel_booking(booking_id)
        
        return CancelBookingResponse(
            booking_id=result['booking_id'],
            status=result['status'],
            refund_amount=result['refund_amount'],
            cancelled_at=result['cancelled_at'],
            message="Booking cancelled successfully"
        )
        
    except BookingValidationError as e:
        logger.error(f"Booking cancellation error: {e.message}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "VALIDATION_ERROR", "message": e.message}
        )
    except Exception as e:
        logger.error(f"Error cancelling booking: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "SERVER_ERROR", "message": "Failed to cancel booking"}
        )
