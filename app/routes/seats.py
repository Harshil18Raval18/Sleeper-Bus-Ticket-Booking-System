"""
Seat Management API Routes

This module provides endpoints for seat availability checking and temporary reservations.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from datetime import date

from app.database import get_db
from app.services.seat_service import get_seat_service, SeatService
from app.schemas.seat_schemas import (
    SeatAvailabilityResponse,
    SeatInfo,
    CreateReservationRequest,
    ReservationResponse,
    CancelReservationResponse
)
from app.logging_config import get_logger

logger = get_logger(__name__)

router = APIRouter(
    prefix="/api/seats",
    tags=["seats"]
)


@router.get("/", response_model=List[SeatInfo])
async def list_all_seats(db: Session = Depends(get_db)):
    """
    Get all seats in the system
    
    Returns all seats with their base information (without availability status).
    Use /availability endpoint to check seat availability for specific routes.
    """
    try:
        seat_service = get_seat_service(db)
        all_seats = seat_service.get_all_seats()
        
        return [SeatInfo(**seat, price=seat['base_price'], status='unknown') for seat in all_seats]
    except Exception as e:
        logger.error(f"Error fetching all seats: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch seats")


@router.get("/availability", response_model=SeatAvailabilityResponse)
async def get_seat_availability(
    from_station: str = Query(..., alias="from", description="Boarding station UUID"),
    to_station: str = Query(..., alias="to", description="Alighting station UUID"),
    travel_date: date = Query(..., alias="date", description="Travel date (YYYY-MM-DD)"),
    db: Session = Depends(get_db)
):
    """
    Get available seats for a route segment
    
    Returns all seats that are available for the specified route segment and date.
    Seats are considered unavailable if they have:
    - A confirmed booking that overlaps with the query segment
    - An active temporary reservation that overlaps with the query segment
    
    **Query Parameters:**
    - from: UUID of boarding station
    - to: UUID of alighting station
    - date: Travel date in YYYY-MM-DD format
    
    **Returns:**
    - List of available seats with pricing based on segment distance
    - Total seat count and available seat count
    """
    try:
        # Validate date is in the future or today
        from datetime import date as date_type
        if travel_date < date_type.today():
            raise HTTPException(
                status_code=400,
                detail="Travel date must be today or in the future"
            )
        
        seat_service = get_seat_service(db)
        
        # Get available seats
        available_seats = seat_service.get_seat_availability(
            boarding_station_id=from_station,
            alighting_station_id=to_station,
            travel_date=travel_date
        )
        
        # Get total seat count
        all_seats = seat_service.get_all_seats()
        total_seats = len(all_seats)
        
        # Convert to response format
        seat_infos = [
            SeatInfo(**seat)
            for seat in available_seats
        ]
        
        return SeatAvailabilityResponse(
            available_seats=seat_infos,
            total_seats=total_seats,
            available_count=len(seat_infos),
            boarding_station_id=from_station,
            alighting_station_id=to_station,
            travel_date=travel_date
        )
        
    except ValueError as e:
        logger.warning(f"Validation error in seat availability: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error getting seat availability: {e}")
        raise HTTPException(
            status_code=500,
            detail="Internal server error while checking seat availability"
        )


@router.post("/reserve", response_model=ReservationResponse)
async def create_reservation(
    request: CreateReservationRequest,
    db: Session = Depends(get_db)
):
    """
    Create temporary seat reservations
    
    Temporarily reserves seats for a specified duration (default 10 minutes).
    This prevents other users from booking these seats while the current user
    completes their booking process.
    
    **Request Body:**
    - seat_ids: List of seat UUIDs to reserve (1-10 seats)
    - boarding_station_id: UUID of boarding station
    - alighting_station_id: UUID of alighting station
    - travel_date: Travel date
    - expiry_minutes: Minutes until reservation expires (1-30, default 10)
    
    **Returns:**
    - Reservation IDs for each seat
    - Expiry timestamp
    
    **Errors:**
    - 400: Invalid input or seats not available
    - 500: Internal server error
    """
    try:
        seat_service = get_seat_service(db)
        
        # Create temporary reservation
        result = seat_service.create_temporary_reservation(
            seat_ids=request.seat_ids,
            boarding_station_id=request.boarding_station_id,
            alighting_station_id=request.alighting_station_id,
            travel_date=request.travel_date,
            expiry_minutes=request.expiry_minutes
        )
        
        return ReservationResponse(
            reservation_ids=result['reservation_ids'],
            seat_ids=result['seat_ids'],
            expires_at=result['expires_at'],
            expiry_minutes=result['expiry_minutes'],
            message=f"Successfully reserved {len(request.seat_ids)} seat(s)"
        )
        
    except ValueError as e:
        logger.warning(f"Validation error in reservation: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error creating reservation: {e}")
        raise HTTPException(
            status_code=500,
            detail="Internal server error while creating reservation"
        )


@router.delete("/reserve/{reservation_id}", response_model=CancelReservationResponse)
async def cancel_reservation(
    reservation_id: str,
    db: Session = Depends(get_db)
):
    """
    Cancel a temporary seat reservation
    
    Releases a temporary seat reservation, making the seats available again.
    
    **Path Parameters:**
    - reservation_id: UUID of the reservation to cancel
    
    **Returns:**
    - Success status and message
    
    **Errors:**
    - 404: Reservation not found
    - 500: Internal server error
    """
    try:
        seat_service = get_seat_service(db)
        
        # Cancel reservation
        success = seat_service.cancel_reservation(reservation_id)
        
        if not success:
            raise HTTPException(
                status_code=404,
                detail=f"Reservation {reservation_id} not found"
            )
        
        return CancelReservationResponse(
            success=True,
            message="Reservation cancelled successfully",
            reservation_id=reservation_id
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error cancelling reservation: {e}")
        raise HTTPException(
            status_code=500,
            detail="Internal server error while cancelling reservation"
        )


@router.post("/cleanup-expired")
async def cleanup_expired_reservations(
    db: Session = Depends(get_db)
):
    """
    Clean up expired temporary reservations
    
    This endpoint is typically called by a background job to periodically
    clean up expired reservations. It can also be called manually for testing.
    
    **Returns:**
    - Number of reservations cleaned up
    """
    try:
        seat_service = get_seat_service(db)
        count = seat_service.cleanup_expired_reservations()
        
        return {
            "success": True,
            "message": f"Cleaned up {count} expired reservation(s)",
            "count": count
        }
        
    except Exception as e:
        logger.error(f"Error cleaning up expired reservations: {e}")
        raise HTTPException(
            status_code=500,
            detail="Internal server error while cleaning up reservations"
        )
