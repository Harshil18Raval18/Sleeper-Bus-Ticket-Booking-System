"""
Unit tests for seed data validation
"""
import pytest
from sqlalchemy.orm import Session
from app.models import Station, Seat, Meal
from app.database import SessionLocal, engine
from scripts.seed_data import seed_stations, seed_seats, seed_meals


@pytest.fixture(scope="function")
def test_db():
    """Create a test database session"""
    from app.models import Base
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    yield db
    db.close()
    Base.metadata.drop_all(bind=engine)


def test_station_sequence_ordering(test_db):
    """Test that stations are ordered by sequence number"""
    stations = seed_stations(test_db)
    
    # Query stations from database
    db_stations = test_db.query(Station).order_by(Station.sequence_number).all()
    
    # Verify count
    assert len(db_stations) == 5
    
    # Verify ordering
    for i in range(len(db_stations) - 1):
        assert db_stations[i].sequence_number < db_stations[i + 1].sequence_number
    
    # Verify specific sequence
    assert db_stations[0].sequence_number == 1
    assert db_stations[1].sequence_number == 2
    assert db_stations[2].sequence_number == 3
    assert db_stations[3].sequence_number == 4
    assert db_stations[4].sequence_number == 5
    
    # Verify names
    assert db_stations[0].name == "Ahmedabad"
    assert db_stations[4].name == "Mumbai"


def test_seat_data_completeness(test_db):
    """Test that all seats have required fields"""
    seats = seed_seats(test_db)
    
    # Query seats from database
    db_seats = test_db.query(Seat).all()
    
    # Verify count
    assert len(db_seats) == 40
    
    # Verify each seat has all required fields
    for seat in db_seats:
        assert seat.seat_number is not None
        assert seat.seat_number != ""
        assert seat.position in ['upper', 'lower', 'side']
        assert seat.base_price is not None
        assert seat.base_price > 0
    
    # Verify distribution
    lower_seats = [s for s in db_seats if s.position == 'lower']
    upper_seats = [s for s in db_seats if s.position == 'upper']
    side_seats = [s for s in db_seats if s.position == 'side']
    
    assert len(lower_seats) == 20
    assert len(upper_seats) == 15
    assert len(side_seats) == 5


def test_meal_data_validity(test_db):
    """Test that all meals have valid data"""
    meals = seed_meals(test_db)
    
    # Query meals from database
    db_meals = test_db.query(Meal).all()
    
    # Verify count
    assert len(db_meals) == 10
    
    # Verify each meal has valid fields
    for meal in db_meals:
        assert meal.name is not None
        assert meal.name != ""
        assert meal.description is not None
        assert meal.price is not None
        assert meal.price > 0
        assert meal.category in ['vegetarian', 'non-vegetarian', 'vegan']
        assert meal.available is True
    
    # Verify categories exist
    categories = set(m.category for m in db_meals)
    assert 'vegetarian' in categories
    assert 'non-vegetarian' in categories
    assert 'vegan' in categories


def test_station_distances_increasing(test_db):
    """Test that station distances increase along the route"""
    stations = seed_stations(test_db)
    
    db_stations = test_db.query(Station).order_by(Station.sequence_number).all()
    
    # Verify distances are increasing
    for i in range(len(db_stations) - 1):
        assert db_stations[i].distance_from_start < db_stations[i + 1].distance_from_start
    
    # Verify first station starts at 0
    assert db_stations[0].distance_from_start == 0
    
    # Verify last station is at expected distance
    assert db_stations[-1].distance_from_start == 470


def test_seat_pricing_by_position(test_db):
    """Test that seat pricing varies by position"""
    seats = seed_seats(test_db)
    
    db_seats = test_db.query(Seat).all()
    
    # Get prices by position
    lower_prices = set(s.base_price for s in db_seats if s.position == 'lower')
    upper_prices = set(s.base_price for s in db_seats if s.position == 'upper')
    side_prices = set(s.base_price for s in db_seats if s.position == 'side')
    
    # Verify consistent pricing within position types
    assert len(lower_prices) == 1  # All lower seats same price
    assert len(upper_prices) == 1  # All upper seats same price
    assert len(side_prices) == 1   # All side seats same price
    
    # Verify price hierarchy (lower > upper > side)
    lower_price = list(lower_prices)[0]
    upper_price = list(upper_prices)[0]
    side_price = list(side_prices)[0]
    
    assert lower_price > upper_price
    assert upper_price > side_price
