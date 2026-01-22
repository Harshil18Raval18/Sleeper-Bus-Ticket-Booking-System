"""
Pytest Configuration and Fixtures

This module contains shared fixtures and configuration for all tests.
"""

import pytest
from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from fastapi.testclient import TestClient
from app.models import Base  # Import Base from models.py where all models are defined
from app.main import app
from app.cache import RedisCache

# Use in-memory SQLite for testing
TEST_DATABASE_URL = "sqlite:///:memory:"


@pytest.fixture(scope="function")
def test_db() -> Generator[Session, None, None]:
    """
    Create a test database session
    
    Yields:
        Test database session
    """
    # Create test engine
    engine = create_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False}
    )
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    # Create session
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestingSessionLocal()
    
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client() -> TestClient:
    """
    Create a test client for API testing
    
    Returns:
        FastAPI test client
    """
    return TestClient(app)


@pytest.fixture(scope="function")
def mock_cache() -> RedisCache:
    """
    Create a mock cache for testing
    
    Returns:
        Mock RedisCache instance
    """
    # For now, return a simple mock
    # In production tests, you might use fakeredis
    cache = RedisCache()
    return cache


@pytest.fixture(scope="function")
def seeded_db(test_db: Session) -> Generator[Session, None, None]:
    """
    Create a test database session with seeded data
    
    Yields:
        Test database session with stations, seats, and meals
    """
    from app.models import Station, Seat, Meal
    from datetime import datetime
    
    # Seed stations (Ahmedabad to Mumbai route)
    stations_data = [
        ("Ahmedabad", 1, 0, "20:00"),
        ("Vadodara", 2, 110, "22:00"),
        ("Surat", 3, 260, "00:30"),
        ("Vapi", 4, 350, "02:30"),
        ("Mumbai", 5, 470, "05:00"),
    ]
    
    for name, seq, distance, time_str in stations_data:
        station = Station(
            name=name,
            sequence_number=seq,
            distance_from_start=distance,
            estimated_arrival_time=datetime.strptime(time_str, "%H:%M").time()
        )
        test_db.add(station)
    
    # Seed seats (40 seats total)
    seat_configs = [
        ("lower", 20, 500.00),  # 20 lower berths
        ("upper", 15, 400.00),  # 15 upper berths
        ("side", 5, 350.00),    # 5 side berths
    ]
    
    seat_counter = 1
    for position, count, base_price in seat_configs:
        for i in range(count):
            seat = Seat(
                seat_number=f"{position[0].upper()}{seat_counter}",
                position=position,
                base_price=base_price
            )
            test_db.add(seat)
            seat_counter += 1
    
    # Seed meals
    meals_data = [
        ("Veg Thali", "Vegetarian meal with rice, dal, vegetables", 150.00, "vegetarian"),
        ("Chicken Biryani", "Spicy chicken biryani with raita", 200.00, "non-vegetarian"),
        ("Paneer Wrap", "Paneer wrap with vegetables", 120.00, "vegetarian"),
        ("Egg Sandwich", "Egg sandwich with mayo", 100.00, "non-vegetarian"),
        ("Vegan Salad", "Fresh vegetable salad", 80.00, "vegan"),
        ("Fish Curry", "Fish curry with rice", 220.00, "non-vegetarian"),
        ("Dal Khichdi", "Comfort food with dal and rice", 100.00, "vegetarian"),
        ("Fruit Bowl", "Seasonal fresh fruits", 90.00, "vegan"),
        ("Mutton Curry", "Spicy mutton curry with roti", 250.00, "non-vegetarian"),
        ("Veg Pulao", "Vegetable pulao with raita", 130.00, "vegetarian"),
    ]
    
    for name, desc, price, category in meals_data:
        meal = Meal(
            name=name,
            description=desc,
            price=price,
            category=category,
            available=True
        )
        test_db.add(meal)
    
    test_db.commit()
    
    yield test_db
