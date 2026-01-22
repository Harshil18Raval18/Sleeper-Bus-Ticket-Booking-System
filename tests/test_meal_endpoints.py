"""
Integration tests for meal API endpoints
"""
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import get_db
from tests.conftest import test_db, seeded_db


client = TestClient(app)


def test_get_meals_endpoint(seeded_db):
    """Test GET /api/meals endpoint"""
    # Override the database dependency
    def override_get_db():
        try:
            yield seeded_db
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    
    try:
        response = client.get("/api/meals")
        
        assert response.status_code == 200
        meals = response.json()
        
        # Should have meals from seeded data
        assert len(meals) > 0
        
        # Check structure of first meal
        first_meal = meals[0]
        assert "meal_id" in first_meal
        assert "name" in first_meal
        assert "description" in first_meal
        assert "price" in first_meal
        assert "category" in first_meal
        assert "available" in first_meal
        
        # Verify category is valid
        assert first_meal["category"] in ["vegetarian", "non-vegetarian", "vegan"]
        
        # Verify price is positive
        assert first_meal["price"] > 0
        
    finally:
        app.dependency_overrides.clear()


def test_calculate_meal_cost_endpoint(seeded_db):
    """Test POST /api/meals/calculate-cost endpoint"""
    from app.models import Meal
    
    # Override the database dependency
    def override_get_db():
        try:
            yield seeded_db
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    
    try:
        # Get some meals from the database
        meals = seeded_db.query(Meal).filter(Meal.available == True).limit(3).all()
        
        if not meals:
            pytest.skip("No meals available in database")
        
        # Create request with meal selections
        meal_selections = [
            {"meal_id": str(meals[0].meal_id), "quantity": 2},
            {"meal_id": str(meals[1].meal_id), "quantity": 1}
        ]
        
        request_data = {
            "meal_selections": meal_selections
        }
        
        response = client.post("/api/meals/calculate-cost", json=request_data)
        
        assert response.status_code == 200
        result = response.json()
        
        # Check response structure
        assert "total_cost" in result
        assert "meal_details" in result
        assert "item_count" in result
        
        # Verify calculations
        expected_cost = float(meals[0].price * 2 + meals[1].price * 1)
        assert abs(result["total_cost"] - expected_cost) < 0.01
        
        # Verify item count
        assert result["item_count"] == 3  # 2 + 1
        
        # Verify meal details
        assert len(result["meal_details"]) == 2
        
    finally:
        app.dependency_overrides.clear()


def test_calculate_meal_cost_with_invalid_meal(seeded_db):
    """Test POST /api/meals/calculate-cost with invalid meal ID"""
    # Override the database dependency
    def override_get_db():
        try:
            yield seeded_db
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    
    try:
        # Create request with invalid meal ID
        request_data = {
            "meal_selections": [
                {"meal_id": "00000000-0000-0000-0000-000000000000", "quantity": 1}
            ]
        }
        
        response = client.post("/api/meals/calculate-cost", json=request_data)
        
        # Should return 404 for invalid meal
        assert response.status_code == 404
        
    finally:
        app.dependency_overrides.clear()


def test_calculate_meal_cost_empty_selection(seeded_db):
    """Test POST /api/meals/calculate-cost with empty selection"""
    # Override the database dependency
    def override_get_db():
        try:
            yield seeded_db
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    
    try:
        # Create request with empty meal selections
        request_data = {
            "meal_selections": []
        }
        
        response = client.post("/api/meals/calculate-cost", json=request_data)
        
        assert response.status_code == 200
        result = response.json()
        
        # Should return zero cost for empty selection
        assert result["total_cost"] == 0.0
        assert result["item_count"] == 0
        assert len(result["meal_details"]) == 0
        
    finally:
        app.dependency_overrides.clear()
