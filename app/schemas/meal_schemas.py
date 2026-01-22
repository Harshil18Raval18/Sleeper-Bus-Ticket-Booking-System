"""
Pydantic schemas for meal-related API requests and responses
"""

from pydantic import BaseModel, Field
from typing import List
from uuid import UUID


class MealResponse(BaseModel):
    """Response schema for meal information"""
    meal_id: str
    name: str
    description: str
    price: float
    category: str
    available: bool
    
    class Config:
        from_attributes = True


class MealSelection(BaseModel):
    """Schema for meal selection in cost calculation"""
    meal_id: str = Field(..., description="UUID of the meal")
    quantity: int = Field(..., ge=1, le=10, description="Quantity of meals (1-10)")


class CalculateMealCostRequest(BaseModel):
    """Request schema for calculating meal cost"""
    meal_selections: List[MealSelection] = Field(..., description="List of meal selections")


class CalculateMealCostResponse(BaseModel):
    """Response schema for meal cost calculation"""
    total_cost: float
    meal_details: List[dict]
    item_count: int
