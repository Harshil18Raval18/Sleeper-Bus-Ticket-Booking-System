"""
Pydantic schemas for booking-related API requests and responses
"""

from pydantic import BaseModel, Field, validator, field_validator
from typing import List, Optional
from datetime import date, datetime
from uuid import UUID
from decimal import Decimal

from app.utils.validators import validate_email, validate_phone, validate_future_date


class PassengerInfo(BaseModel):
    """Passenger information for booking"""
    name: str = Field(..., min_length=1, max_length=255, description="Passenger name")
    email: str = Field(..., description="Passenger email address")
    phone: str = Field(..., description="Passenger phone number")
    
    @field_validator('email')
    @classmethod
    def validate_email_format(cls, v):
        """Validate email format"""
        if not validate_email(v):
            raise ValueError("Invalid email format")
        return v
    
    @field_validator('phone')
    @classmethod
    def validate_phone_format(cls, v):
        """Validate phone format"""
        if not validate_phone(v):
            raise ValueError("Invalid phone format")
        return v


class MealSelection(BaseModel):
    """Meal selection for booking"""
    meal_id: str = Field(..., description="UUID of meal")
    quantity: int = Field(1, ge=1, le=10, description="Quantity of meals")


class CreateBookingRequest(BaseModel):
    """Request schema for creating a booking"""
    passenger_info: PassengerInfo = Field(..., description="Passenger information")
    seat_ids: List[str] = Field(..., min_length=1, max_length=10, description="List of seat UUIDs")
    boarding_station_id: str = Field(..., description="UUID of boarding station")
    alighting_station_id: str = Field(..., description="UUID of alighting station")
    travel_date: date = Field(..., description="Date of travel")
    meal_selections: Optional[List[MealSelection]] = Field(default=[], description="Optional meal selections")
    
    @field_validator('travel_date')
    @classmethod
    def validate_future_date_field(cls, v):
        """Ensure travel date is in the future"""
        if not validate_future_date(v):
            raise ValueError("Travel date must be in the future")
        return v


class BookingSeatInfo(BaseModel):
    """Seat information in booking response"""
    seat_id: str
    seat_number: str
    position: str
    price: float


class BookingMealInfo(BaseModel):
    """Meal information in booking response"""
    meal_id: str
    name: str
    quantity: int
    price: float
    total_price: float


class CreateBookingResponse(BaseModel):
    """Response schema for booking creation"""
    booking_id: str
    passenger_name: str
    passenger_email: str
    seats: List[BookingSeatInfo]
    boarding_station_name: str
    alighting_station_name: str
    travel_date: date
    meals: List[BookingMealInfo]
    total_amount: float
    status: str
    created_at: datetime
    confirmed_at: Optional[datetime] = None
    message: str


class BookingDetailResponse(BaseModel):
    """Response schema for booking details"""
    booking_id: str
    passenger_id: str
    passenger_name: str
    passenger_email: str
    passenger_phone: str
    seats: List[BookingSeatInfo]
    boarding_station_id: str
    boarding_station_name: str
    alighting_station_id: str
    alighting_station_name: str
    travel_date: date
    meals: List[BookingMealInfo]
    total_amount: float
    status: str
    created_at: datetime
    confirmed_at: Optional[datetime] = None
    cancelled_at: Optional[datetime] = None


class BookingHistoryResponse(BaseModel):
    """Response schema for booking history"""
    bookings: List[BookingDetailResponse]
    total_count: int


class CancelBookingResponse(BaseModel):
    """Response schema for booking cancellation"""
    booking_id: str
    status: str
    refund_amount: float
    cancelled_at: datetime
    message: str


class PaymentRequest(BaseModel):
    """Mock payment request"""
    booking_id: str
    amount: float
    payment_method: str = Field(default="mock", description="Payment method (mock for testing)")


class PaymentResponse(BaseModel):
    """Mock payment response"""
    success: bool
    transaction_id: Optional[str] = None
    message: str
