"""
Validation middleware and utilities for the Sleeper Bus Booking System
Provides comprehensive input validation and error handling
"""
import re
from datetime import date, datetime
from typing import Dict, List, Any, Optional
from pydantic import BaseModel, validator, EmailStr
from fastapi import HTTPException, status


class ErrorDetail(BaseModel):
    """Error detail structure"""
    field: str
    message: str


class ErrorResponse(BaseModel):
    """Standardized error response format"""
    code: str
    message: str
    details: List[ErrorDetail] = []
    timestamp: str


class ValidationError(Exception):
    """Custom validation error"""
    def __init__(self, code: str, message: str, details: List[Dict[str, str]] = None):
        self.code = code
        self.message = message
        self.details = details or []
        super().__init__(self.message)


def validate_email(email: str) -> bool:
    """
    Validate email format
    **Validates: Requirements 9.2**
    """
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(email_pattern, email) is not None


def validate_phone(phone: str) -> bool:
    """
    Validate phone number format
    Accepts formats: +1234567890, 1234567890, +12 345 678 90
    **Validates: Requirements 9.2**
    """
    # Remove spaces and dashes
    cleaned_phone = re.sub(r'[\s-]', '', phone)
    
    # Check if it matches international format
    phone_pattern = r'^\+?[1-9]\d{9,14}$'
    return re.match(phone_pattern, cleaned_phone) is not None


def validate_future_date(travel_date: date) -> bool:
    """
    Validate that travel date is in the future
    **Validates: Requirements 9.4**
    """
    return travel_date >= date.today()


def validate_required_fields(data: Dict[str, Any], required_fields: List[str]) -> List[ErrorDetail]:
    """
    Validate that all required fields are present and not empty
    **Validates: Requirements 9.1**
    """
    errors = []
    
    for field in required_fields:
        if field not in data:
            errors.append(ErrorDetail(
                field=field,
                message=f"Field '{field}' is required"
            ))
        elif data[field] is None or (isinstance(data[field], str) and not data[field].strip()):
            errors.append(ErrorDetail(
                field=field,
                message=f"Field '{field}' cannot be empty"
            ))
    
    return errors


def validate_booking_request(booking_data: Dict[str, Any]) -> List[ErrorDetail]:
    """
    Comprehensive validation for booking requests
    **Validates: Requirements 9.1, 9.2, 9.4**
    """
    errors = []
    
    # Check required fields
    required_fields = [
        'passenger_name',
        'passenger_email',
        'passenger_phone',
        'seat_ids',
        'boarding_station_id',
        'alighting_station_id',
        'travel_date'
    ]
    
    errors.extend(validate_required_fields(booking_data, required_fields))
    
    # If required fields are missing, return early
    if errors:
        return errors
    
    # Validate email format
    if not validate_email(booking_data['passenger_email']):
        errors.append(ErrorDetail(
            field='passenger_email',
            message='Invalid email format'
        ))
    
    # Validate phone format
    if not validate_phone(booking_data['passenger_phone']):
        errors.append(ErrorDetail(
            field='passenger_phone',
            message='Invalid phone number format. Use format: +1234567890'
        ))
    
    # Validate seat_ids is not empty
    if not booking_data['seat_ids'] or len(booking_data['seat_ids']) == 0:
        errors.append(ErrorDetail(
            field='seat_ids',
            message='At least one seat must be selected'
        ))
    
    # Validate travel date
    try:
        if isinstance(booking_data['travel_date'], str):
            travel_date = datetime.strptime(booking_data['travel_date'], '%Y-%m-%d').date()
        else:
            travel_date = booking_data['travel_date']
        
        if not validate_future_date(travel_date):
            errors.append(ErrorDetail(
                field='travel_date',
                message='Travel date must be in the future'
            ))
    except (ValueError, TypeError):
        errors.append(ErrorDetail(
            field='travel_date',
            message='Invalid date format. Use YYYY-MM-DD'
        ))
    
    return errors


def create_error_response(
    code: str,
    message: str,
    details: List[ErrorDetail] = None,
    status_code: int = status.HTTP_400_BAD_REQUEST
) -> HTTPException:
    """
    Create a standardized error response
    **Validates: Requirements 6.7**
    """
    error_response = ErrorResponse(
        code=code,
        message=message,
        details=details or [],
        timestamp=datetime.utcnow().isoformat() + 'Z'
    )
    
    return HTTPException(
        status_code=status_code,
        detail=error_response.dict()
    )


def validate_station_pair(boarding_seq: int, alighting_seq: int) -> bool:
    """
    Validate that alighting station comes after boarding station
    **Validates: Requirements 2.2**
    """
    return alighting_seq > boarding_seq


class BookingValidator:
    """Validator class for booking operations"""
    
    @staticmethod
    def validate_create_booking(booking_data: Dict[str, Any]) -> None:
        """
        Validate booking creation request
        Raises HTTPException if validation fails
        **Validates: Requirements 9.1, 9.2, 9.3, 9.4**
        """
        errors = validate_booking_request(booking_data)
        
        if errors:
            raise create_error_response(
                code="VALIDATION_ERROR",
                message="Invalid booking request",
                details=errors,
                status_code=status.HTTP_400_BAD_REQUEST
            )
    
    @staticmethod
    def validate_seat_availability_request(
        boarding_station_id: str,
        alighting_station_id: str,
        travel_date: date
    ) -> None:
        """
        Validate seat availability request
        **Validates: Requirements 9.4**
        """
        errors = []
        
        if not boarding_station_id:
            errors.append(ErrorDetail(
                field='boarding_station_id',
                message='Boarding station ID is required'
            ))
        
        if not alighting_station_id:
            errors.append(ErrorDetail(
                field='alighting_station_id',
                message='Alighting station ID is required'
            ))
        
        if not validate_future_date(travel_date):
            errors.append(ErrorDetail(
                field='travel_date',
                message='Travel date must be in the future'
            ))
        
        if errors:
            raise create_error_response(
                code="VALIDATION_ERROR",
                message="Invalid seat availability request",
                details=errors,
                status_code=status.HTTP_400_BAD_REQUEST
            )
    
    @staticmethod
    def validate_cancellation_request(booking_id: str) -> None:
        """
        Validate cancellation request
        **Validates: Requirements 9.1**
        """
        if not booking_id or not booking_id.strip():
            raise create_error_response(
                code="VALIDATION_ERROR",
                message="Invalid cancellation request",
                details=[ErrorDetail(
                    field='booking_id',
                    message='Booking ID is required'
                )],
                status_code=status.HTTP_400_BAD_REQUEST
            )


def handle_not_found(resource_type: str, resource_id: str) -> HTTPException:
    """
    Create a 404 Not Found error response
    **Validates: Requirements 6.7**
    """
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail={
            "code": "NOT_FOUND",
            "message": f"{resource_type} not found",
            "details": [{
                "field": f"{resource_type.lower()}_id",
                "message": f"{resource_type} with ID '{resource_id}' does not exist"
            }],
            "timestamp": datetime.utcnow().isoformat() + 'Z'
        }
    )


def handle_conflict(message: str, details: List[ErrorDetail] = None) -> HTTPException:
    """
    Create a 409 Conflict error response
    **Validates: Requirements 6.7**
    """
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail={
            "code": "CONFLICT",
            "message": message,
            "details": [d.dict() for d in (details or [])],
            "timestamp": datetime.utcnow().isoformat() + 'Z'
        }
    )


def handle_server_error(message: str = "Internal server error") -> HTTPException:
    """
    Create a 500 Internal Server Error response
    **Validates: Requirements 6.7**
    """
    return HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail={
            "code": "INTERNAL_ERROR",
            "message": message,
            "details": [],
            "timestamp": datetime.utcnow().isoformat() + 'Z'
        }
    )
