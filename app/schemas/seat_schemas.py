"""
Pydantic schemas for seat-related API requests and responses
"""

from pydantic import BaseModel, Field, validator
from typing import List, Optional
from datetime import date, datetime
from uuid import UUID


class SeatAvailabilityRequest(BaseModel):
    """Request schema for checking seat availability"""
    boarding_station_id: str = Field(..., description="UUID of boarding station")
    alighting_station_id: str = Field(..., description="UUID of alighting station")
    travel_date: date = Field(..., description="Date of travel")
    
    @validator('travel_date')
    def validate_future_date(cls, v):
        """Ensure travel date is in the future"""
        if v < date.today():
            raise ValueError("Travel date must be in the future")
        return v


class SeatInfo(BaseModel):
    """Schema for seat information"""
    seat_id: str
    seat_number: str
    position: str
    base_price: float
    price: float
    status: str


class SeatAvailabilityResponse(BaseModel):
    """Response schema for seat availability"""
    available_seats: List[SeatInfo]
    total_seats: int
    available_count: int
    boarding_station_id: str
    alighting_station_id: str
    travel_date: date


class CreateReservationRequest(BaseModel):
    """Request schema for creating temporary seat reservation"""
    seat_ids: List[str] = Field(..., min_items=1, max_items=10, description="List of seat UUIDs to reserve")
    boarding_station_id: str = Field(..., description="UUID of boarding station")
    alighting_station_id: str = Field(..., description="UUID of alighting station")
    travel_date: date = Field(..., description="Date of travel")
    expiry_minutes: Optional[int] = Field(10, ge=1, le=30, description="Minutes until reservation expires")
    
    @validator('travel_date')
    def validate_future_date(cls, v):
        """Ensure travel date is in the future"""
        if v < date.today():
            raise ValueError("Travel date must be in the future")
        return v


class ReservationResponse(BaseModel):
    """Response schema for reservation creation"""
    reservation_ids: List[str]
    seat_ids: List[str]
    expires_at: str
    expiry_minutes: int
    message: str


class CancelReservationResponse(BaseModel):
    """Response schema for reservation cancellation"""
    success: bool
    message: str
    reservation_id: str
