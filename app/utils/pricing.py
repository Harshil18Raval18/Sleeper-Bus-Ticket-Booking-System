"""
Pricing Utilities

This module contains utility functions for price calculations.
"""

from typing import List
from decimal import Decimal


def calculate_distance_price(
    base_price: Decimal,
    distance: int,
    price_per_100km: Decimal = Decimal('225')
) -> Decimal:
    """
    Calculate price based on distance traveled
    
    Pricing: ₹200-250 per 100km (default ₹225)
    
    Args:
        base_price: Base price for the seat (used as minimum)
        distance: Distance in kilometers
        price_per_100km: Price per 100km (default ₹225)
        
    Returns:
        Calculated price based on distance
    """
    # Calculate price: (distance / 100) * price_per_100km
    distance_price = (Decimal(distance) / Decimal(100)) * price_per_100km
    
    # Use the higher of base_price or distance_price
    return max(base_price, distance_price)


def calculate_total_amount(
    seat_prices: List[Decimal],
    meal_prices: List[Decimal]
) -> Decimal:
    """
    Calculate total booking amount
    
    Args:
        seat_prices: List of seat prices
        meal_prices: List of meal prices
        
    Returns:
        Total amount (sum of all seats and meals)
    """
    total_seats = sum(seat_prices)
    total_meals = sum(meal_prices)
    return total_seats + total_meals


def calculate_refund_amount(
    total_amount: Decimal,
    travel_date: any,
    current_date: any
) -> Decimal:
    """
    Calculate refund amount based on cancellation policy
    
    Cancellation Policy:
    - More than 7 days: 100% refund
    - 3-7 days: 75% refund
    - 1-2 days: 50% refund
    - Less than 1 day: 25% refund
    
    Args:
        total_amount: Original booking amount
        travel_date: Travel date
        current_date: Current date
        
    Returns:
        Refund amount based on policy
    """
    days_until_departure = (travel_date - current_date).days
    
    if days_until_departure > 7:
        return total_amount
    elif days_until_departure >= 3:
        return total_amount * Decimal('0.75')
    elif days_until_departure >= 1:
        return total_amount * Decimal('0.50')
    else:
        return total_amount * Decimal('0.25')
