"""
Meal Service
Handles meal-related business logic
"""
from sqlalchemy.orm import Session
from app.models import Meal
from typing import List, Dict
from decimal import Decimal


class MealService:
    """Service for meal operations"""
    
    @staticmethod
    def get_all_meals(db: Session) -> List[Meal]:
        """
        Get all available meals
        """
        return db.query(Meal).filter(Meal.available == True).all()
    
    @staticmethod
    def get_meal_by_id(db: Session, meal_id: str) -> Meal:
        """
        Get a meal by ID
        """
        return db.query(Meal).filter(Meal.meal_id == meal_id).first()
    
    @staticmethod
    def calculate_meal_cost(db: Session, meal_selections: List[Dict]) -> Dict:
        """
        Calculate total cost for selected meals
        
        Args:
            db: Database session
            meal_selections: List of dicts with meal_id and quantity
            
        Returns:
            Dict with total_cost, meal_details, and item_count
        """
        total_cost = Decimal('0.00')
        meal_details = []
        item_count = 0
        
        for selection in meal_selections:
            meal_id = selection['meal_id']
            quantity = selection['quantity']
            
            # Get meal from database
            meal = db.query(Meal).filter(Meal.meal_id == meal_id).first()
            
            if not meal:
                raise ValueError(f"Meal with ID {meal_id} not found")
            
            if not meal.available:
                raise ValueError(f"Meal '{meal.name}' is not available")
            
            # Calculate cost for this meal
            meal_cost = meal.price * quantity
            total_cost += meal_cost
            item_count += quantity
            
            meal_details.append({
                "meal_id": str(meal.meal_id),
                "name": meal.name,
                "price": float(meal.price),
                "quantity": quantity,
                "subtotal": float(meal_cost)
            })
        
        return {
            "total_cost": float(total_cost),
            "meal_details": meal_details,
            "item_count": item_count
        }
