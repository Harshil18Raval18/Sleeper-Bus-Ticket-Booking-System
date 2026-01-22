"""
SQLAlchemy ORM Models for Sleeper Bus Booking System
"""
from sqlalchemy import Column, String, Integer, Numeric, Boolean, DateTime, Date, Time, ForeignKey, CheckConstraint, Index, TypeDecorator, CHAR
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import relationship, validates
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
import uuid
import re

Base = declarative_base()


class GUID(TypeDecorator):
    """Platform-independent GUID type.
    
    Uses PostgreSQL's UUID type, otherwise uses CHAR(36), storing as stringified hex values.
    """
    impl = CHAR
    cache_ok = True

    def load_dialect_impl(self, dialect):
        if dialect.name == 'postgresql':
            return dialect.type_descriptor(PG_UUID())
        else:
            return dialect.type_descriptor(CHAR(36))

    def process_bind_param(self, value, dialect):
        if value is None:
            return value
        elif dialect.name == 'postgresql':
            return str(value)
        else:
            if isinstance(value, uuid.UUID):
                return str(value)
            else:
                return str(uuid.UUID(value))

    def process_result_value(self, value, dialect):
        if value is None:
            return value
        else:
            if isinstance(value, uuid.UUID):
                return value
            else:
                return uuid.UUID(value)


class Passenger(Base):
    """Passenger model"""
    __tablename__ = 'passengers'
    
    passenger_id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    phone = Column(String(20), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    bookings = relationship("Booking", back_populates="passenger")
    
    @validates('email')
    def validate_email(self, key, email):
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, email):
            raise ValueError(f"Invalid email format: {email}")
        return email
    
    @validates('phone')
    def validate_phone(self, key, phone):
        """Validate phone format"""
        pattern = r'^\+?[1-9]\d{1,14}$'
        if not re.match(pattern, phone):
            raise ValueError(f"Invalid phone format: {phone}")
        return phone


class Station(Base):
    """Station model"""
    __tablename__ = 'stations'
    
    station_id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    sequence_number = Column(Integer, nullable=False)
    distance_from_start = Column(Integer, nullable=False)
    estimated_arrival_time = Column(Time, nullable=False)
    
    # Relationships
    boarding_bookings = relationship("Booking", foreign_keys="Booking.boarding_station_id", back_populates="boarding_station")
    alighting_bookings = relationship("Booking", foreign_keys="Booking.alighting_station_id", back_populates="alighting_station")
    boarding_reservations = relationship("SeatReservation", foreign_keys="SeatReservation.boarding_station_id")
    alighting_reservations = relationship("SeatReservation", foreign_keys="SeatReservation.alighting_station_id")


class Seat(Base):
    """Seat model"""
    __tablename__ = 'seats'
    
    seat_id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    seat_number = Column(String(10), nullable=False)
    position = Column(String(20), nullable=False)
    base_price = Column(Numeric(10, 2), nullable=False)
    
    __table_args__ = (
        CheckConstraint("position IN ('upper', 'lower', 'side')", name='check_position'),
    )
    
    # Relationships
    booking_seats = relationship("BookingSeat", back_populates="seat")
    reservations = relationship("SeatReservation", back_populates="seat")


class Booking(Base):
    """Booking model"""
    __tablename__ = 'bookings'
    
    booking_id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    passenger_id = Column(GUID(), ForeignKey('passengers.passenger_id'), nullable=False)
    boarding_station_id = Column(GUID(), ForeignKey('stations.station_id'), nullable=False)
    alighting_station_id = Column(GUID(), ForeignKey('stations.station_id'), nullable=False)
    travel_date = Column(Date, nullable=False)
    total_amount = Column(Numeric(10, 2), nullable=False)
    status = Column(String(20), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    confirmed_at = Column(DateTime, nullable=True)
    cancelled_at = Column(DateTime, nullable=True)
    
    __table_args__ = (
        CheckConstraint("status IN ('pending', 'confirmed', 'cancelled')", name='check_status'),
        Index('idx_bookings_passenger', 'passenger_id'),
        Index('idx_bookings_date', 'travel_date'),
        Index('idx_bookings_status', 'status'),
    )
    
    # Relationships
    passenger = relationship("Passenger", back_populates="bookings")
    boarding_station = relationship("Station", foreign_keys=[boarding_station_id], back_populates="boarding_bookings")
    alighting_station = relationship("Station", foreign_keys=[alighting_station_id], back_populates="alighting_bookings")
    booking_seats = relationship("BookingSeat", back_populates="booking", cascade="all, delete-orphan")
    booking_meals = relationship("BookingMeal", back_populates="booking", cascade="all, delete-orphan")


class Meal(Base):
    """Meal model"""
    __tablename__ = 'meals'
    
    meal_id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    description = Column(String, nullable=True)
    price = Column(Numeric(10, 2), nullable=False)
    category = Column(String(20), nullable=False)
    available = Column(Boolean, default=True)
    
    __table_args__ = (
        CheckConstraint("category IN ('vegetarian', 'non-vegetarian', 'vegan')", name='check_category'),
    )
    
    # Relationships
    booking_meals = relationship("BookingMeal", back_populates="meal")


class BookingSeat(Base):
    """Association table for Booking and Seat (Many-to-Many)"""
    __tablename__ = 'booking_seats'
    
    booking_id = Column(GUID(), ForeignKey('bookings.booking_id'), primary_key=True)
    seat_id = Column(GUID(), ForeignKey('seats.seat_id'), primary_key=True)
    
    __table_args__ = (
        Index('idx_booking_seats_seat', 'seat_id'),
    )
    
    # Relationships
    booking = relationship("Booking", back_populates="booking_seats")
    seat = relationship("Seat", back_populates="booking_seats")


class BookingMeal(Base):
    """Association table for Booking and Meal (Many-to-Many)"""
    __tablename__ = 'booking_meals'
    
    booking_id = Column(GUID(), ForeignKey('bookings.booking_id'), primary_key=True)
    meal_id = Column(GUID(), ForeignKey('meals.meal_id'), primary_key=True)
    quantity = Column(Integer, nullable=False, default=1)
    
    # Relationships
    booking = relationship("Booking", back_populates="booking_meals")
    meal = relationship("Meal", back_populates="booking_meals")


class SeatReservation(Base):
    """Temporary seat reservation model"""
    __tablename__ = 'seat_reservations'
    
    reservation_id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    seat_id = Column(GUID(), ForeignKey('seats.seat_id'), nullable=False)
    travel_date = Column(Date, nullable=False)
    boarding_station_id = Column(GUID(), ForeignKey('stations.station_id'), nullable=False)
    alighting_station_id = Column(GUID(), ForeignKey('stations.station_id'), nullable=False)
    expires_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        Index('idx_reservations_expiry', 'expires_at'),
    )
    
    # Relationships
    seat = relationship("Seat", back_populates="reservations")
    boarding_station = relationship("Station", foreign_keys=[boarding_station_id], back_populates="boarding_reservations")
    alighting_station = relationship("Station", foreign_keys=[alighting_station_id], back_populates="alighting_reservations")
