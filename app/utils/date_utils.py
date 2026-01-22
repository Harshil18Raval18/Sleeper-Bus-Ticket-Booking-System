"""
Date and Time Utilities

This module contains utility functions for date and time operations.
"""

from datetime import date, datetime, timedelta
from typing import Optional


def is_future_date(check_date: date) -> bool:
    """
    Check if a date is in the future
    
    Args:
        check_date: Date to check
        
    Returns:
        True if date is in the future, False otherwise
    """
    return check_date > date.today()


def calculate_days_until(target_date: date) -> int:
    """
    Calculate number of days until a target date
    
    Args:
        target_date: Target date
        
    Returns:
        Number of days until target date (negative if in the past)
    """
    delta = target_date - date.today()
    return delta.days


def get_day_of_week(check_date: date) -> int:
    """
    Get day of week for a date
    
    Args:
        check_date: Date to check
        
    Returns:
        Day of week (0=Monday, 6=Sunday)
    """
    return check_date.weekday()


def is_weekend(check_date: date) -> bool:
    """
    Check if a date falls on a weekend
    
    Args:
        check_date: Date to check
        
    Returns:
        True if weekend (Saturday or Sunday), False otherwise
    """
    return check_date.weekday() in [5, 6]


def add_minutes(base_time: datetime, minutes: int) -> datetime:
    """
    Add minutes to a datetime
    
    Args:
        base_time: Base datetime
        minutes: Minutes to add
        
    Returns:
        New datetime with minutes added
    """
    return base_time + timedelta(minutes=minutes)
