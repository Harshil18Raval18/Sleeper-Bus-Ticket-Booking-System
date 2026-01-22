-- ============================================================================
-- Sleeper Bus Ticket Booking System - Database Schema
-- ============================================================================
-- This script creates all tables, indexes, and constraints for the system
-- Requirements: 7.3 (Data Persistence and Integrity)
-- ============================================================================

-- Enable UUID extension for PostgreSQL
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================================================
-- DROP TABLES (for clean reinstall)
-- ============================================================================
-- Drop tables in reverse order of dependencies to avoid foreign key conflicts

DROP TABLE IF EXISTS booking_meals CASCADE;
DROP TABLE IF EXISTS booking_seats CASCADE;
DROP TABLE IF EXISTS seat_reservations CASCADE;
DROP TABLE IF EXISTS bookings CASCADE;
DROP TABLE IF EXISTS meals CASCADE;
DROP TABLE IF EXISTS seats CASCADE;
DROP TABLE IF EXISTS stations CASCADE;
DROP TABLE IF EXISTS passengers CASCADE;

-- ============================================================================
-- PASSENGERS TABLE
-- ============================================================================
-- Stores passenger information for bookings
-- Each passenger can have multiple bookings

CREATE TABLE passengers (
    passenger_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    phone VARCHAR(20) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    
    -- Constraints
    CONSTRAINT chk_passenger_name_not_empty CHECK (LENGTH(TRIM(name)) > 0),
    CONSTRAINT chk_passenger_email_format CHECK (email ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'),
    CONSTRAINT chk_passenger_phone_not_empty CHECK (LENGTH(TRIM(phone)) > 0)
);

-- Indexes for passengers
CREATE INDEX idx_passengers_email ON passengers(email);
CREATE INDEX idx_passengers_phone ON passengers(phone);
CREATE INDEX idx_passengers_created_at ON passengers(created_at);

-- Comments for passengers table
COMMENT ON TABLE passengers IS 'Stores passenger information for the booking system';
COMMENT ON COLUMN passengers.passenger_id IS 'Unique identifier for each passenger';
COMMENT ON COLUMN passengers.email IS 'Unique email address for passenger identification';
COMMENT ON COLUMN passengers.phone IS 'Contact phone number for booking notifications';

-- ============================================================================
-- STATIONS TABLE
-- ============================================================================
-- Stores bus route stations from Ahmedabad to Mumbai
-- Stations are ordered by sequence_number

CREATE TABLE stations (
    station_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL UNIQUE,
    sequence_number INTEGER NOT NULL UNIQUE,
    distance_from_start INTEGER NOT NULL,
    estimated_arrival_time TIME NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    
    -- Constraints
    CONSTRAINT chk_station_name_not_empty CHECK (LENGTH(TRIM(name)) > 0),
    CONSTRAINT chk_station_sequence_positive CHECK (sequence_number > 0),
    CONSTRAINT chk_station_distance_non_negative CHECK (distance_from_start >= 0)
);

-- Indexes for stations
CREATE UNIQUE INDEX idx_stations_sequence ON stations(sequence_number);
CREATE INDEX idx_stations_name ON stations(name);

-- Comments for stations table
COMMENT ON TABLE stations IS 'Bus route stations from Ahmedabad to Mumbai';
COMMENT ON COLUMN stations.sequence_number IS 'Order of station on the route (1-based)';
COMMENT ON COLUMN stations.distance_from_start IS 'Distance in kilometers from Ahmedabad';
COMMENT ON COLUMN stations.estimated_arrival_time IS 'Expected arrival time at this station';

-- ============================================================================
-- SEATS TABLE
-- ============================================================================
-- Stores seat inventory for the bus
-- Each seat has a position (upper/lower/side) and base price

CREATE TABLE seats (
    seat_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    seat_number VARCHAR(10) NOT NULL UNIQUE,
    position VARCHAR(20) NOT NULL,
    base_price DECIMAL(10,2) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    
    -- Constraints
    CONSTRAINT chk_seat_number_not_empty CHECK (LENGTH(TRIM(seat_number)) > 0),
    CONSTRAINT chk_seat_position_valid CHECK (position IN ('upper', 'lower', 'side')),
    CONSTRAINT chk_seat_price_positive CHECK (base_price > 0)
);

-- Indexes for seats
CREATE UNIQUE INDEX idx_seats_number ON seats(seat_number);
CREATE INDEX idx_seats_position ON seats(position);
CREATE INDEX idx_seats_price ON seats(base_price);

-- Comments for seats table
COMMENT ON TABLE seats IS 'Seat inventory for the sleeper bus';
COMMENT ON COLUMN seats.position IS 'Seat position: upper, lower, or side berth';
COMMENT ON COLUMN seats.base_price IS 'Base price for the seat (varies by position)';

-- ============================================================================
-- MEALS TABLE
-- ============================================================================
-- Stores available meal options for booking
-- Meals can be vegetarian, non-vegetarian, or vegan

CREATE TABLE meals (
    meal_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    price DECIMAL(10,2) NOT NULL,
    category VARCHAR(20) NOT NULL,
    available BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    
    -- Constraints
    CONSTRAINT chk_meal_name_not_empty CHECK (LENGTH(TRIM(name)) > 0),
    CONSTRAINT chk_meal_price_positive CHECK (price > 0),
    CONSTRAINT chk_meal_category_valid CHECK (category IN ('vegetarian', 'non-vegetarian', 'vegan'))
);

-- Indexes for meals
CREATE INDEX idx_meals_category ON meals(category);
CREATE INDEX idx_meals_available ON meals(available);
CREATE INDEX idx_meals_price ON meals(price);

-- Comments for meals table
COMMENT ON TABLE meals IS 'Available meal options for passengers';
COMMENT ON COLUMN meals.category IS 'Meal type: vegetarian, non-vegetarian, or vegan';
COMMENT ON COLUMN meals.available IS 'Whether the meal is currently available for ordering';

-- ============================================================================
-- BOOKINGS TABLE
-- ============================================================================
-- Stores booking information
-- Each booking is associated with a passenger and route segment

CREATE TABLE bookings (
    booking_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    passenger_id UUID NOT NULL REFERENCES passengers(passenger_id) ON DELETE CASCADE,
    boarding_station_id UUID NOT NULL REFERENCES stations(station_id) ON DELETE RESTRICT,
    alighting_station_id UUID NOT NULL REFERENCES stations(station_id) ON DELETE RESTRICT,
    travel_date DATE NOT NULL,
    total_amount DECIMAL(10,2) NOT NULL,
    status VARCHAR(20) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    confirmed_at TIMESTAMP,
    cancelled_at TIMESTAMP,
    
    -- Constraints
    CONSTRAINT chk_booking_status_valid CHECK (status IN ('pending', 'confirmed', 'cancelled')),
    CONSTRAINT chk_booking_amount_positive CHECK (total_amount > 0),
    CONSTRAINT chk_booking_travel_date_future CHECK (travel_date >= CURRENT_DATE),
    CONSTRAINT chk_booking_stations_different CHECK (boarding_station_id != alighting_station_id),
    CONSTRAINT chk_booking_confirmed_at_when_confirmed CHECK (
        (status = 'confirmed' AND confirmed_at IS NOT NULL) OR 
        (status != 'confirmed' AND confirmed_at IS NULL)
    ),
    CONSTRAINT chk_booking_cancelled_at_when_cancelled CHECK (
        (status = 'cancelled' AND cancelled_at IS NOT NULL) OR 
        (status != 'cancelled' AND cancelled_at IS NULL)
    )
);

-- Indexes for bookings (critical for performance)
CREATE INDEX idx_bookings_passenger ON bookings(passenger_id);
CREATE INDEX idx_bookings_date ON bookings(travel_date);
CREATE INDEX idx_bookings_status ON bookings(status);
CREATE INDEX idx_bookings_boarding_station ON bookings(boarding_station_id);
CREATE INDEX idx_bookings_alighting_station ON bookings(alighting_station_id);
CREATE INDEX idx_bookings_created_at ON bookings(created_at);
CREATE INDEX idx_bookings_passenger_status ON bookings(passenger_id, status);
CREATE INDEX idx_bookings_date_status ON bookings(travel_date, status);

-- Comments for bookings table
COMMENT ON TABLE bookings IS 'Passenger booking records';
COMMENT ON COLUMN bookings.status IS 'Booking status: pending, confirmed, or cancelled';
COMMENT ON COLUMN bookings.total_amount IS 'Total booking amount including seats and meals';
COMMENT ON COLUMN bookings.travel_date IS 'Date of travel';
COMMENT ON COLUMN bookings.confirmed_at IS 'Timestamp when booking was confirmed';
COMMENT ON COLUMN bookings.cancelled_at IS 'Timestamp when booking was cancelled';

-- ============================================================================
-- BOOKING_SEATS TABLE (Many-to-Many)
-- ============================================================================
-- Associates seats with bookings
-- A booking can have multiple seats, and a seat can be in multiple bookings
-- (for different date/route segments)

CREATE TABLE booking_seats (
    booking_id UUID NOT NULL REFERENCES bookings(booking_id) ON DELETE CASCADE,
    seat_id UUID NOT NULL REFERENCES seats(seat_id) ON DELETE RESTRICT,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    
    -- Primary key is composite
    PRIMARY KEY (booking_id, seat_id)
);

-- Indexes for booking_seats (critical for seat availability queries)
CREATE INDEX idx_booking_seats_seat ON booking_seats(seat_id);
CREATE INDEX idx_booking_seats_booking ON booking_seats(booking_id);

-- Comments for booking_seats table
COMMENT ON TABLE booking_seats IS 'Many-to-many relationship between bookings and seats';
COMMENT ON COLUMN booking_seats.booking_id IS 'Reference to the booking';
COMMENT ON COLUMN booking_seats.seat_id IS 'Reference to the seat';

-- ============================================================================
-- BOOKING_MEALS TABLE (Many-to-Many)
-- ============================================================================
-- Associates meals with bookings
-- A booking can have multiple meals with quantities

CREATE TABLE booking_meals (
    booking_id UUID NOT NULL REFERENCES bookings(booking_id) ON DELETE CASCADE,
    meal_id UUID NOT NULL REFERENCES meals(meal_id) ON DELETE RESTRICT,
    quantity INTEGER NOT NULL DEFAULT 1,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    
    -- Primary key is composite
    PRIMARY KEY (booking_id, meal_id),
    
    -- Constraints
    CONSTRAINT chk_booking_meals_quantity_positive CHECK (quantity > 0)
);

-- Indexes for booking_meals
CREATE INDEX idx_booking_meals_meal ON booking_meals(meal_id);
CREATE INDEX idx_booking_meals_booking ON booking_meals(booking_id);

-- Comments for booking_meals table
COMMENT ON TABLE booking_meals IS 'Many-to-many relationship between bookings and meals';
COMMENT ON COLUMN booking_meals.quantity IS 'Number of this meal ordered in the booking';

-- ============================================================================
-- SEAT_RESERVATIONS TABLE
-- ============================================================================
-- Stores temporary seat reservations (10-minute holds)
-- Used to prevent double-booking during checkout process

CREATE TABLE seat_reservations (
    reservation_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    seat_id UUID NOT NULL REFERENCES seats(seat_id) ON DELETE CASCADE,
    travel_date DATE NOT NULL,
    boarding_station_id UUID NOT NULL REFERENCES stations(station_id) ON DELETE CASCADE,
    alighting_station_id UUID NOT NULL REFERENCES stations(station_id) ON DELETE CASCADE,
    expires_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    
    -- Constraints
    CONSTRAINT chk_reservation_travel_date_future CHECK (travel_date >= CURRENT_DATE),
    CONSTRAINT chk_reservation_expires_after_created CHECK (expires_at > created_at),
    CONSTRAINT chk_reservation_stations_different CHECK (boarding_station_id != alighting_station_id)
);

-- Indexes for seat_reservations (critical for expiry cleanup and availability checks)
CREATE INDEX idx_seat_reservations_expiry ON seat_reservations(expires_at);
CREATE INDEX idx_seat_reservations_seat ON seat_reservations(seat_id);
CREATE INDEX idx_seat_reservations_date ON seat_reservations(travel_date);
CREATE INDEX idx_seat_reservations_seat_date ON seat_reservations(seat_id, travel_date);
CREATE INDEX idx_seat_reservations_active ON seat_reservations(expires_at) WHERE expires_at > NOW();

-- Comments for seat_reservations table
COMMENT ON TABLE seat_reservations IS 'Temporary seat holds during booking process (10-minute expiry)';
COMMENT ON COLUMN seat_reservations.expires_at IS 'Timestamp when the reservation expires';
COMMENT ON COLUMN seat_reservations.travel_date IS 'Date of travel for this reservation';

-- ============================================================================
-- TRIGGERS
-- ============================================================================

-- Trigger to update updated_at timestamp on passengers
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER update_passengers_updated_at
    BEFORE UPDATE ON passengers
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_meals_updated_at
    BEFORE UPDATE ON meals
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ============================================================================
-- VIEWS
-- ============================================================================

-- View for active bookings with passenger and station details
CREATE OR REPLACE VIEW active_bookings_view AS
SELECT 
    b.booking_id,
    b.travel_date,
    b.total_amount,
    b.status,
    b.created_at,
    p.passenger_id,
    p.name AS passenger_name,
    p.email AS passenger_email,
    p.phone AS passenger_phone,
    bs.station_id AS boarding_station_id,
    bs.name AS boarding_station_name,
    bs.sequence_number AS boarding_sequence,
    as_table.station_id AS alighting_station_id,
    as_table.name AS alighting_station_name,
    as_table.sequence_number AS alighting_sequence,
    COUNT(DISTINCT bks.seat_id) AS seat_count,
    COUNT(DISTINCT bkm.meal_id) AS meal_count
FROM bookings b
JOIN passengers p ON b.passenger_id = p.passenger_id
JOIN stations bs ON b.boarding_station_id = bs.station_id
JOIN stations as_table ON b.alighting_station_id = as_table.station_id
LEFT JOIN booking_seats bks ON b.booking_id = bks.booking_id
LEFT JOIN booking_meals bkm ON b.booking_id = bkm.booking_id
WHERE b.status IN ('pending', 'confirmed')
GROUP BY 
    b.booking_id, b.travel_date, b.total_amount, b.status, b.created_at,
    p.passenger_id, p.name, p.email, p.phone,
    bs.station_id, bs.name, bs.sequence_number,
    as_table.station_id, as_table.name, as_table.sequence_number;

COMMENT ON VIEW active_bookings_view IS 'Consolidated view of active bookings with passenger and station details';

-- ============================================================================
-- FUNCTIONS
-- ============================================================================

-- Function to check if a seat is available for a route segment
CREATE OR REPLACE FUNCTION is_seat_available(
    p_seat_id UUID,
    p_travel_date DATE,
    p_boarding_sequence INTEGER,
    p_alighting_sequence INTEGER
)
RETURNS BOOLEAN AS $$
DECLARE
    v_is_available BOOLEAN;
BEGIN
    -- Check if seat has any overlapping bookings
    SELECT NOT EXISTS (
        SELECT 1
        FROM bookings b
        JOIN booking_seats bs ON b.booking_id = bs.booking_id
        JOIN stations boarding ON b.boarding_station_id = boarding.station_id
        JOIN stations alighting ON b.alighting_station_id = alighting.station_id
        WHERE bs.seat_id = p_seat_id
        AND b.travel_date = p_travel_date
        AND b.status IN ('confirmed', 'pending')
        AND NOT (
            alighting.sequence_number <= p_boarding_sequence OR
            boarding.sequence_number >= p_alighting_sequence
        )
    ) INTO v_is_available;
    
    RETURN v_is_available;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION is_seat_available IS 'Checks if a seat is available for a specific route segment and date';

-- Function to clean up expired reservations
CREATE OR REPLACE FUNCTION cleanup_expired_reservations()
RETURNS INTEGER AS $$
DECLARE
    v_deleted_count INTEGER;
BEGIN
    DELETE FROM seat_reservations
    WHERE expires_at < NOW();
    
    GET DIAGNOSTICS v_deleted_count = ROW_COUNT;
    
    RETURN v_deleted_count;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION cleanup_expired_reservations IS 'Deletes expired seat reservations and returns count of deleted rows';

-- Function to get booking statistics
CREATE OR REPLACE FUNCTION get_booking_statistics(p_travel_date DATE)
RETURNS TABLE (
    total_bookings BIGINT,
    confirmed_bookings BIGINT,
    pending_bookings BIGINT,
    cancelled_bookings BIGINT,
    total_revenue DECIMAL(10,2),
    total_seats_booked BIGINT,
    occupancy_rate DECIMAL(5,2)
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        COUNT(DISTINCT b.booking_id) AS total_bookings,
        COUNT(DISTINCT CASE WHEN b.status = 'confirmed' THEN b.booking_id END) AS confirmed_bookings,
        COUNT(DISTINCT CASE WHEN b.status = 'pending' THEN b.booking_id END) AS pending_bookings,
        COUNT(DISTINCT CASE WHEN b.status = 'cancelled' THEN b.booking_id END) AS cancelled_bookings,
        COALESCE(SUM(CASE WHEN b.status = 'confirmed' THEN b.total_amount ELSE 0 END), 0) AS total_revenue,
        COUNT(DISTINCT CASE WHEN b.status IN ('confirmed', 'pending') THEN bs.seat_id END) AS total_seats_booked,
        ROUND(
            (COUNT(DISTINCT CASE WHEN b.status IN ('confirmed', 'pending') THEN bs.seat_id END)::DECIMAL / 
            (SELECT COUNT(*) FROM seats)::DECIMAL) * 100, 
            2
        ) AS occupancy_rate
    FROM bookings b
    LEFT JOIN booking_seats bs ON b.booking_id = bs.booking_id
    WHERE b.travel_date = p_travel_date;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION get_booking_statistics IS 'Returns booking statistics for a specific travel date';

-- ============================================================================
-- GRANTS (Optional - adjust based on your user setup)
-- ============================================================================
-- These grants are examples. Adjust based on your actual database users.

-- Grant permissions to application user (replace 'app_user' with your actual user)
-- GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO app_user;
-- GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO app_user;
-- GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO app_user;

-- ============================================================================
-- SCHEMA VALIDATION
-- ============================================================================

-- Verify all tables were created
DO $$
DECLARE
    v_table_count INTEGER;
BEGIN
    SELECT COUNT(*) INTO v_table_count
    FROM information_schema.tables
    WHERE table_schema = 'public'
    AND table_type = 'BASE TABLE'
    AND table_name IN (
        'passengers', 'stations', 'seats', 'meals', 
        'bookings', 'booking_seats', 'booking_meals', 'seat_reservations'
    );
    
    IF v_table_count = 8 THEN
        RAISE NOTICE 'SUCCESS: All 8 tables created successfully';
    ELSE
        RAISE WARNING 'WARNING: Expected 8 tables, found %', v_table_count;
    END IF;
END $$;

-- ============================================================================
-- END OF SCHEMA
-- ============================================================================
