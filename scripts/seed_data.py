"""
Seed data script for Sleeper Bus Booking System
Populates database with initial data including stations, seats, meals, and historical bookings
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal, engine
from app.models import Base, Station, Seat, Meal, Passenger, Booking, BookingSeat, BookingMeal
from datetime import datetime, timedelta, date, time
from decimal import Decimal
import random
import uuid


def seed_stations(db):
    """Seed 5 stations on Ahmedabad → Mumbai route"""
    stations_data = [
        {"name": "Ahmedabad", "sequence_number": 1, "distance_from_start": 0, "estimated_arrival_time": "20:00"},
        {"name": "Vadodara", "sequence_number": 2, "distance_from_start": 110, "estimated_arrival_time": "22:00"},
        {"name": "Surat", "sequence_number": 3, "distance_from_start": 260, "estimated_arrival_time": "00:30"},
        {"name": "Vapi", "sequence_number": 4, "distance_from_start": 350, "estimated_arrival_time": "02:30"},
        {"name": "Mumbai", "sequence_number": 5, "distance_from_start": 470, "estimated_arrival_time": "05:00"},
    ]
    
    stations = []
    for data in stations_data:
        station = Station(
            name=data["name"],
            sequence_number=data["sequence_number"],
            distance_from_start=data["distance_from_start"],
            estimated_arrival_time=datetime.strptime(data["estimated_arrival_time"], "%H:%M").time()
        )
        db.add(station)
        stations.append(station)
    
    db.commit()
    print(f"✓ Seeded {len(stations)} stations")
    return stations


def seed_seats(db):
    """Seed 40 seats (20 lower, 15 upper, 5 side berths)"""
    seats = []
    
    # 20 lower berths
    for i in range(1, 21):
        seat = Seat(
            seat_number=f"L{i}",
            position="lower",
            base_price=600.00
        )
        db.add(seat)
        seats.append(seat)
    
    # 15 upper berths
    for i in range(1, 16):
        seat = Seat(
            seat_number=f"U{i}",
            position="upper",
            base_price=500.00
        )
        db.add(seat)
        seats.append(seat)
    
    # 5 side berths
    for i in range(1, 6):
        seat = Seat(
            seat_number=f"S{i}",
            position="side",
            base_price=450.00
        )
        db.add(seat)
        seats.append(seat)
    
    db.commit()
    print(f"✓ Seeded {len(seats)} seats (20 lower, 15 upper, 5 side)")
    return seats


def seed_meals(db):
    """Seed 10 meal options"""
    meals_data = [
        {"name": "Veg Thali", "description": "Traditional vegetarian meal with rice, roti, dal, and vegetables", "price": 150.00, "category": "vegetarian"},
        {"name": "Paneer Butter Masala", "description": "Cottage cheese in rich tomato gravy with naan", "price": 180.00, "category": "vegetarian"},
        {"name": "Dal Makhani Combo", "description": "Creamy black lentils with rice and roti", "price": 140.00, "category": "vegetarian"},
        {"name": "Chicken Biryani", "description": "Aromatic basmati rice with tender chicken pieces", "price": 220.00, "category": "non-vegetarian"},
        {"name": "Butter Chicken Meal", "description": "Creamy chicken curry with naan and rice", "price": 240.00, "category": "non-vegetarian"},
        {"name": "Egg Curry Combo", "description": "Boiled eggs in spicy gravy with rice", "price": 160.00, "category": "non-vegetarian"},
        {"name": "Vegan Buddha Bowl", "description": "Quinoa, chickpeas, vegetables, and tahini dressing", "price": 190.00, "category": "vegan"},
        {"name": "Vegan Pasta", "description": "Whole wheat pasta with vegetables in tomato sauce", "price": 170.00, "category": "vegan"},
        {"name": "Fruit Salad", "description": "Fresh seasonal fruits with lemon dressing", "price": 100.00, "category": "vegan"},
        {"name": "Sandwich Combo", "description": "Grilled vegetable sandwich with chips and juice", "price": 120.00, "category": "vegetarian"},
    ]
    
    meals = []
    for data in meals_data:
        meal = Meal(
            name=data["name"],
            description=data["description"],
            price=data["price"],
            category=data["category"],
            available=True
        )
        db.add(meal)
        meals.append(meal)
    
    db.commit()
    print(f"✓ Seeded {len(meals)} meal options")
    return meals


def seed_historical_bookings(db, stations, seats, meals, count=150):
    """Generate historical bookings for ML training"""
    passengers = []
    bookings = []
    
    # Create sample passengers
    for i in range(50):
        passenger = Passenger(
            name=f"Passenger {i+1}",
            email=f"passenger{i+1}@example.com",
            phone=f"+919{random.randint(100000000, 999999999)}"
        )
        db.add(passenger)
        passengers.append(passenger)
    
    db.commit()
    
    # Generate bookings
    for i in range(count):
        # Random passenger
        passenger = random.choice(passengers)
        
        # Random station pair (ensure alighting comes after boarding)
        boarding_idx = random.randint(0, len(stations) - 2)
        alighting_idx = random.randint(boarding_idx + 1, len(stations) - 1)
        boarding_station = stations[boarding_idx]
        alighting_station = stations[alighting_idx]
        
        # Random date in the past (for historical data)
        days_ago = random.randint(1, 180)
        travel_date = date.today() - timedelta(days=days_ago)
        
        # Random seats (1-3 seats per booking)
        num_seats = random.randint(1, 3)
        selected_seats = random.sample(seats, num_seats)
        
        # Random meals (0-2 meals per booking)
        num_meals = random.randint(0, 2)
        selected_meals = random.sample(meals, num_meals) if num_meals > 0 else []
        
        # Calculate total amount
        distance = alighting_station.distance_from_start - boarding_station.distance_from_start
        price_per_km = Decimal('1.0')
        seat_total = sum(seat.base_price + (Decimal(str(distance)) * price_per_km) for seat in selected_seats)
        meal_total = sum(meal.price for meal in selected_meals)
        total_amount = seat_total + meal_total
        
        # Random status (90% confirmed, 10% cancelled)
        status = "confirmed" if random.random() < 0.9 else "cancelled"
        
        # Create booking
        booking = Booking(
            passenger_id=passenger.passenger_id,
            boarding_station_id=boarding_station.station_id,
            alighting_station_id=alighting_station.station_id,
            travel_date=travel_date,
            total_amount=total_amount,
            status=status,
            created_at=datetime.now() - timedelta(days=days_ago + 1),
            confirmed_at=datetime.now() - timedelta(days=days_ago) if status == "confirmed" else None,
            cancelled_at=datetime.now() - timedelta(days=days_ago - random.randint(1, 5)) if status == "cancelled" else None
        )
        db.add(booking)
        db.flush()
        
        # Add booking-seat associations
        for seat in selected_seats:
            booking_seat = BookingSeat(
                booking_id=booking.booking_id,
                seat_id=seat.seat_id
            )
            db.add(booking_seat)
        
        # Add booking-meal associations
        for meal in selected_meals:
            booking_meal = BookingMeal(
                booking_id=booking.booking_id,
                meal_id=meal.meal_id,
                quantity=1
            )
            db.add(booking_meal)
        
        bookings.append(booking)
    
    db.commit()
    print(f"✓ Seeded {len(bookings)} historical bookings with {len(passengers)} passengers")
    return bookings


def main():
    """Main seed function"""
    print("Starting database seeding...")
    
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    # Create session
    db = SessionLocal()
    
    try:
        # Seed data
        stations = seed_stations(db)
        seats = seed_seats(db)
        meals = seed_meals(db)
        bookings = seed_historical_bookings(db, stations, seats, meals, count=150)
        
        print("\n✅ Database seeding completed successfully!")
        print(f"   - {len(stations)} stations")
        print(f"   - {len(seats)} seats")
        print(f"   - {len(meals)} meals")
        print(f"   - {len(bookings)} historical bookings")
        
    except Exception as e:
        print(f"\n❌ Error during seeding: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
