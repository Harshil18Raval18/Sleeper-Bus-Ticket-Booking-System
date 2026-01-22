"""
Meal API Routes
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.meal_service import MealService
from app.schemas.meal_schemas import (
    MealResponse,
    CalculateMealCostRequest,
    CalculateMealCostResponse
)
from typing import List


router = APIRouter(prefix="/api/meals", tags=["meals"])


@router.get("", response_model=List[MealResponse])
def get_meals(db: Session = Depends(get_db)):
    """
    Get all available meals
    """
    meals = MealService.get_all_meals(db)
    
    return [
        {
            "meal_id": str(meal.meal_id),
            "name": meal.name,
            "description": meal.description or "",
            "price": float(meal.price),
            "category": meal.category,
            "available": meal.available
        }
        for meal in meals
    ]


@router.get("/{meal_id}", response_model=MealResponse)
def get_meal(meal_id: str, db: Session = Depends(get_db)):
    """
    Get a specific meal by ID
    """
    meal = MealService.get_meal_by_id(db, meal_id)
    if not meal:
        raise HTTPException(status_code=404, detail="Meal not found")
    
    return {
        "meal_id": str(meal.meal_id),
        "name": meal.name,
        "description": meal.description or "",
        "price": float(meal.price),
        "category": meal.category,
        "available": meal.available
    }


@router.post("/calculate-cost", response_model=CalculateMealCostResponse)
def calculate_meal_cost(
    request: CalculateMealCostRequest,
    db: Session = Depends(get_db)
):
    """
    Calculate total cost for selected meals
    """
    try:
        # Convert Pydantic models to dicts for service layer
        meal_selections = [
            {"meal_id": selection.meal_id, "quantity": selection.quantity}
            for selection in request.meal_selections
        ]
        
        result = MealService.calculate_meal_cost(db, meal_selections)
        return result
        
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating meal cost: {str(e)}")
