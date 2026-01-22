"""
Validation Utilities

This module contains validation functions for common data types.
"""

import re
from typing import Optional
from datetime import date, datetime


def validate_email(email: str) -> bool:
    """
    Validate email format
    
    Args:
        email: Email address to validate
        
    Returns:
        True if valid, False otherwise
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_phone(phone: str) -> bool:
    """
    Validate phone number format (Indian format)
    
    Args:
        phone: Phone number to validate
        
    Returns:
        True if valid, False otherwise
    """
    # Remove spaces, dashes, and parentheses
    cleaned = re.sub(r'[\s\-\(\)]', '', phone)
    
    # Check for valid Indian phone number (10 digits, optionally with +91 or 91 prefix)
    pattern = r'^(\+91|91)?[6-9]\d{9}$'
    return bool(re.match(pattern, cleaned))


def validate_future_date(travel_date: date) -> bool:
    """
    Validate that a date is in the future
    
    Args:
        travel_date: Date to validate
        
    Returns:
        True if date is in the future, False otherwise
    """
    today = date.today()
    return travel_date > today


def validate_station_sequence(
    boarding_sequence: int,
    alighting_sequence: int
) -> bool:
    """
    Validate that alighting station comes after boarding station
    
    Args:
        boarding_sequence: Sequence number of boarding station
        alighting_sequence: Sequence number of alighting station
        
    Returns:
        True if valid sequence, False otherwise
    """
    return alighting_sequence > boarding_sequence
