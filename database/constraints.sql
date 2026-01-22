-- ============================================================================
-- Sleeper Bus Ticket Booking System - Constraints and Referential Integrity
-- ============================================================================
-- This script defines all foreign key constraints and business rule constraints
-- Requirements: 7.3 (Data Persistence and Integrity)
-- ============================================================================

-- ============================================================================
-- FOREIGN KEY CONSTRAINTS
-- ============================================================================

-- ============================================================================
-- BOOKINGS TABLE FOREIGN KEYS
-- ============================================================================

-- Passenger reference (CASCADE delete - if passenger deleted, delete their bookings)
ALTER TABLE bookings
ADD CONSTRAINT fk_bookings_passenger
FOREIGN KEY (passenger_id) 
REFERENCES passengers(passenger_id) 
ON DELETE CASCADE
ON UPDATE CASCADE;

-- Boarding station reference (RESTRICT delete - cannot delete station with bookings)
ALTER TABLE bookings
ADD CONSTRAINT fk_bookings_boarding_station
FOREIGN KEY (boarding_station_id) 
REFERENCES stations(station_id) 
ON DELETE RESTRICT
ON UPDATE CASCADE;

-- Alighting station reference (RESTRICT delete - cannot delete station with bookings)
ALTER TABLE bookings
ADD CONSTRAINT fk_bookings_alighting_station
FOREIGN KEY (alighting_station_id) 
REFERENCES stations(station_id) 
ON DELETE RESTRICT
ON UPDATE CASCADE;

-- ============================================================================
-- BOOKING_SEATS TABLE FOREIGN KEYS
-- ============================================================================

-- Booking reference (CASCADE delete - if booking deleted, delete seat associations)
ALTER TABLE booking_seats
ADD CONSTRAINT fk_booking_seats_booking
FOREIGN KEY (booking_id) 
REFERENCES bookings(booking_id) 
ON DELETE CASCADE
ON UPDATE CASCADE;

-- Seat reference (RESTRICT delete - cannot delete seat with bookings)
ALTER TABLE booking_seats
ADD CONSTRAINT fk_booking_seats_seat
FOREIGN KEY (seat_id) 
REFERENCES seats(seat_id) 
ON DELETE RESTRICT
ON UPDATE CASCADE;

-- ============================================================================
-- BOOKING_MEALS TABLE FOREIGN KEYS
-- ============================================================================

-- Booking reference (CASCADE delete - if booking deleted, delete meal associations)
ALTER TABLE booking_meals
ADD CONSTRAINT fk_booking_meals_booking
FOREIGN KEY (booking_id) 
REFERENCES bookings(booking_id) 
ON DELETE CASCADE
ON UPDATE CASCADE;

-- Meal reference (RESTRICT delete - cannot delete meal with bookings)
ALTER TABLE booking_meals
ADD CONSTRAINT fk_booking_meals_meal
FOREIGN KEY (meal_id) 
REFERENCES meals(meal_id) 
ON DELETE RESTRICT
ON UPDATE CASCADE;

-- ============================================================================
-- SEAT_RESERVATIONS TABLE FOREIGN KEYS
-- ============================================================================

-- Seat reference (CASCADE delete - if seat deleted, delete reservations)
ALTER TABLE seat_reservations
ADD CONSTRAINT fk_seat_reservations_seat
FOREIGN KEY (seat_id) 
REFERENCES seats(seat_id) 
ON DELETE CASCADE
ON UPDATE CASCADE;

-- Boarding station reference (CASCADE delete - if station deleted, delete reservations)
ALTER TABLE seat_reservations
ADD CONSTRAINT fk_seat_reservations_boarding_station
FOREIGN KEY (boarding_station_id) 
REFERENCES stations(station_id) 
ON DELETE CASCADE
ON UPDATE CASCADE;

-- Alighting station reference (CASCADE delete - if station deleted, delete reservations)
ALTER TABLE seat_reservations
ADD CONSTRAINT fk_seat_reservations_alighting_station
FOREIGN KEY (alighting_station_id) 
REFERENCES stations(station_id) 
ON DELETE CASCADE
ON UPDATE CASCADE;

-- ============================================================================
-- CHECK CONSTRAINTS (Business Rules)
-- ============================================================================

-- ============================================================================
-- PASSENGERS TABLE CONSTRAINTS
-- ============================================================================

-- Ensure passenger name is not empty
ALTER TABLE passengers
ADD CONSTRAINT chk_passenger_name_not_empty 
CHECK (LENGTH(TRIM(name)) > 0);

-- Ensure email format is valid (basic regex)
ALTER TABLE passengers
ADD CONSTRAINT chk_passenger_email_format 
CHECK (email ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$');

-- Ensure phone is not empty
ALTER TABLE passengers
ADD CONSTRAINT chk_passenger_phone_not_empty 
CHECK (LENGTH(TRIM(phone)) > 0);

-- Ensure phone contains only valid characters (digits, spaces, +, -, ())
ALTER TABLE passengers
ADD CONSTRAINT chk_passenger_phone_format 
CHECK (phone ~ '^[0-9\s\+\-\(\)]+$');

-- ============================================================================
-- STATIONS TABLE CONSTRAINTS
-- ============================================================================

-- Ensure station name is not empty
ALTER TABLE stations
ADD CONSTRAINT chk_station_name_not_empty 
CHECK (LENGTH(TRIM(name)) > 0);

-- Ensure sequence number is positive
ALTER TABLE stations
ADD CONSTRAINT chk_station_sequence_positive 
CHECK (sequence_number > 0);

-- Ensure distance is non-negative
ALTER TABLE stations
ADD CONSTRAINT chk_station_distance_non_negative 
CHECK (distance_from_start >= 0);

-- ============================================================================
-- SEATS TABLE CONSTRAINTS
-- ============================================================================

-- Ensure seat number is not empty
ALTER TABLE seats
ADD CONSTRAINT chk_seat_number_not_empty 
CHECK (LENGTH(TRIM(seat_number)) > 0);

-- Ensure position is valid (upper, lower, or side)
ALTER TABLE seats
ADD CONSTRAINT chk_seat_position_valid 
CHECK (position IN ('upper', 'lower', 'side'));

-- Ensure base price is positive
ALTER TABLE seats
ADD CONSTRAINT chk_seat_price_positive 
CHECK (base_price > 0);

-- Ensure base price is reasonable (not too high)
ALTER TABLE seats
ADD CONSTRAINT chk_seat_price_reasonable 
CHECK (base_price <= 10000.00);

-- ============================================================================
-- MEALS TABLE CONSTRAINTS
-- ============================================================================

-- Ensure meal name is not empty
ALTER TABLE meals
ADD CONSTRAINT chk_meal_name_not_empty 
CHECK (LENGTH(TRIM(name)) > 0);

-- Ensure price is positive
ALTER TABLE meals
ADD CONSTRAINT chk_meal_price_positive 
CHECK (price > 0);

-- Ensure price is reasonable (not too high)
ALTER TABLE meals
ADD CONSTRAINT chk_meal_price_reasonable 
CHECK (price <= 1000.00);

-- Ensure category is valid
ALTER TABLE meals
ADD CONSTRAINT chk_meal_category_valid 
CHECK (category IN ('vegetarian', 'non-vegetarian', 'vegan'));

-- ============================================================================
-- BOOKINGS TABLE CONSTRAINTS
-- ============================================================================

-- Ensure status is valid
ALTER TABLE bookings
ADD CONSTRAINT chk_booking_status_valid 
CHECK (status IN ('pending', 'confirmed', 'cancelled'));

-- Ensure total amount is positive
ALTER TABLE bookings
ADD CONSTRAINT chk_booking_amount_positive 
CHECK (total_amount > 0);

-- Ensure total amount is reasonable (not too high)
ALTER TABLE bookings
ADD CONSTRAINT chk_booking_amount_reasonable 
CHECK (total_amount <= 100000.00);

-- Ensure travel date is not in the past
ALTER TABLE bookings
ADD CONSTRAINT chk_booking_travel_date_future 
CHECK (travel_date >= CURRENT_DATE);

-- Ensure boarding and alighting stations are different
ALTER TABLE bookings
ADD CONSTRAINT chk_booking_stations_different 
CHECK (boarding_station_id != alighting_station_id);

-- Ensure confirmed_at is set when status is confirmed
ALTER TABLE bookings
ADD CONSTRAINT chk_booking_confirmed_at_when_confirmed 
CHECK (
    (status = 'confirmed' AND confirmed_at IS NOT NULL) OR 
    (status != 'confirmed' AND confirmed_at IS NULL)
);

-- Ensure cancelled_at is set when status is cancelled
ALTER TABLE bookings
ADD CONSTRAINT chk_booking_cancelled_at_when_cancelled 
CHECK (
    (status = 'cancelled' AND cancelled_at IS NOT NULL) OR 
    (status != 'cancelled' AND cancelled_at IS NULL)
);

-- Ensure confirmed_at is after created_at
ALTER TABLE bookings
ADD CONSTRAINT chk_booking_confirmed_after_created 
CHECK (confirmed_at IS NULL OR confirmed_at >= created_at);

-- Ensure cancelled_at is after created_at
ALTER TABLE bookings
ADD CONSTRAINT chk_booking_cancelled_after_created 
CHECK (cancelled_at IS NULL OR cancelled_at >= created_at);

-- ============================================================================
-- BOOKING_MEALS TABLE CONSTRAINTS
-- ============================================================================

-- Ensure quantity is positive
ALTER TABLE booking_meals
ADD CONSTRAINT chk_booking_meals_quantity_positive 
CHECK (quantity > 0);

-- Ensure quantity is reasonable (not too high)
ALTER TABLE booking_meals
ADD CONSTRAINT chk_booking_meals_quantity_reasonable 
CHECK (quantity <= 10);

-- ============================================================================
-- SEAT_RESERVATIONS TABLE CONSTRAINTS
-- ============================================================================

-- Ensure travel date is not in the past
ALTER TABLE seat_reservations
ADD CONSTRAINT chk_reservation_travel_date_future 
CHECK (travel_date >= CURRENT_DATE);

-- Ensure expires_at is after created_at
ALTER TABLE seat_reservations
ADD CONSTRAINT chk_reservation_expires_after_created 
CHECK (expires_at > created_at);

-- Ensure boarding and alighting stations are different
ALTER TABLE seat_reservations
ADD CONSTRAINT chk_reservation_stations_different 
CHECK (boarding_station_id != alighting_station_id);

-- Ensure reservation duration is reasonable (max 15 minutes)
ALTER TABLE seat_reservations
ADD CONSTRAINT chk_reservation_duration_reasonable 
CHECK (expires_at <= created_at + INTERVAL '15 minutes');

-- ============================================================================
-- UNIQUE CONSTRAINTS
-- ============================================================================

-- Ensure passenger email is unique
ALTER TABLE passengers
ADD CONSTRAINT uq_passengers_email 
UNIQUE (email);

-- Ensure station name is unique
ALTER TABLE stations
ADD CONSTRAINT uq_stations_name 
UNIQUE (name);

-- Ensure station sequence is unique
ALTER TABLE stations
ADD CONSTRAINT uq_stations_sequence 
UNIQUE (sequence_number);

-- Ensure seat number is unique
ALTER TABLE seats
ADD CONSTRAINT uq_seats_number 
UNIQUE (seat_number);

-- ============================================================================
-- COMPLEX BUSINESS RULE CONSTRAINTS
-- ============================================================================

-- Ensure alighting station comes after boarding station (sequence-based)
-- This is enforced at application level and validated via trigger

CREATE OR REPLACE FUNCTION validate_station_sequence()
RETURNS TRIGGER AS $$
DECLARE
    v_boarding_sequence INTEGER;
    v_alighting_sequence INTEGER;
BEGIN
    -- Get sequence numbers for both stations
    SELECT sequence_number INTO v_boarding_sequence
    FROM stations WHERE station_id = NEW.boarding_station_id;
    
    SELECT sequence_number INTO v_alighting_sequence
    FROM stations WHERE station_id = NEW.alighting_station_id;
    
    -- Validate that alighting comes after boarding
    IF v_alighting_sequence <= v_boarding_sequence THEN
        RAISE EXCEPTION 'Alighting station must come after boarding station in route sequence';
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Apply trigger to bookings table
CREATE TRIGGER trg_validate_booking_station_sequence
    BEFORE INSERT OR UPDATE ON bookings
    FOR EACH ROW
    EXECUTE FUNCTION validate_station_sequence();

-- Apply trigger to seat_reservations table
CREATE TRIGGER trg_validate_reservation_station_sequence
    BEFORE INSERT OR UPDATE ON seat_reservations
    FOR EACH ROW
    EXECUTE FUNCTION validate_station_sequence();

-- ============================================================================
-- PREVENT DOUBLE BOOKING CONSTRAINT
-- ============================================================================
-- This constraint prevents booking the same seat for overlapping segments
-- Implemented via trigger for complex validation

CREATE OR REPLACE FUNCTION prevent_double_booking()
RETURNS TRIGGER AS $$
DECLARE
    v_booking_id UUID;
    v_seat_id UUID;
    v_travel_date DATE;
    v_boarding_seq INTEGER;
    v_alighting_seq INTEGER;
    v_conflict_count INTEGER;
BEGIN
    -- Get booking details
    SELECT 
        b.booking_id,
        b.travel_date,
        bs_boarding.sequence_number,
        bs_alighting.sequence_number
    INTO 
        v_booking_id,
        v_travel_date,
        v_boarding_seq,
        v_alighting_seq
    FROM bookings b
    JOIN stations bs_boarding ON b.boarding_station_id = bs_boarding.station_id
    JOIN stations bs_alighting ON b.alighting_station_id = bs_alighting.station_id
    WHERE b.booking_id = NEW.booking_id;
    
    -- Check for overlapping bookings for this seat
    SELECT COUNT(*) INTO v_conflict_count
    FROM booking_seats bs
    JOIN bookings b ON bs.booking_id = b.booking_id
    JOIN stations boarding ON b.boarding_station_id = boarding.station_id
    JOIN stations alighting ON b.alighting_station_id = alighting.station_id
    WHERE bs.seat_id = NEW.seat_id
    AND b.travel_date = v_travel_date
    AND b.status IN ('confirmed', 'pending')
    AND b.booking_id != NEW.booking_id
    AND NOT (
        alighting.sequence_number <= v_boarding_seq OR
        boarding.sequence_number >= v_alighting_seq
    );
    
    IF v_conflict_count > 0 THEN
        RAISE EXCEPTION 'Seat % is already booked for overlapping segment on %', 
            NEW.seat_id, v_travel_date;
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Apply trigger to booking_seats table
CREATE TRIGGER trg_prevent_double_booking
    BEFORE INSERT OR UPDATE ON booking_seats
    FOR EACH ROW
    EXECUTE FUNCTION prevent_double_booking();

-- ============================================================================
-- AUDIT TRAIL CONSTRAINTS
-- ============================================================================
-- Ensure audit fields are properly maintained

CREATE OR REPLACE FUNCTION enforce_audit_fields()
RETURNS TRIGGER AS $$
BEGIN
    -- Ensure created_at is set and not modified
    IF TG_OP = 'INSERT' THEN
        NEW.created_at = NOW();
    ELSIF TG_OP = 'UPDATE' THEN
        NEW.created_at = OLD.created_at;  -- Prevent modification
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Apply to all tables with created_at
CREATE TRIGGER trg_enforce_audit_passengers
    BEFORE INSERT OR UPDATE ON passengers
    FOR EACH ROW
    EXECUTE FUNCTION enforce_audit_fields();

CREATE TRIGGER trg_enforce_audit_stations
    BEFORE INSERT OR UPDATE ON stations
    FOR EACH ROW
    EXECUTE FUNCTION enforce_audit_fields();

CREATE TRIGGER trg_enforce_audit_seats
    BEFORE INSERT OR UPDATE ON seats
    FOR EACH ROW
    EXECUTE FUNCTION enforce_audit_fields();

CREATE TRIGGER trg_enforce_audit_meals
    BEFORE INSERT OR UPDATE ON meals
    FOR EACH ROW
    EXECUTE FUNCTION enforce_audit_fields();

CREATE TRIGGER trg_enforce_audit_bookings
    BEFORE INSERT OR UPDATE ON bookings
    FOR EACH ROW
    EXECUTE FUNCTION enforce_audit_fields();

-- ============================================================================
-- CONSTRAINT VALIDATION QUERY
-- ============================================================================
-- Run this query to verify all constraints are in place

/*
SELECT
    tc.constraint_name,
    tc.table_name,
    tc.constraint_type,
    cc.check_clause
FROM information_schema.table_constraints tc
LEFT JOIN information_schema.check_constraints cc 
    ON tc.constraint_name = cc.constraint_name
WHERE tc.table_schema = 'public'
AND tc.table_name IN (
    'passengers', 'stations', 'seats', 'meals',
    'bookings', 'booking_seats', 'booking_meals', 'seat_reservations'
)
ORDER BY tc.table_name, tc.constraint_type, tc.constraint_name;
*/

-- ============================================================================
-- REFERENTIAL INTEGRITY NOTES
-- ============================================================================

/*
FOREIGN KEY DELETE BEHAVIORS:

1. CASCADE:
   - bookings.passenger_id -> passengers.passenger_id
   - booking_seats.booking_id -> bookings.booking_id
   - booking_meals.booking_id -> bookings.booking_id
   - seat_reservations.seat_id -> seats.seat_id
   - seat_reservations.boarding_station_id -> stations.station_id
   - seat_reservations.alighting_station_id -> stations.station_id
   
   Rationale: When parent is deleted, child records should also be deleted

2. RESTRICT:
   - bookings.boarding_station_id -> stations.station_id
   - bookings.alighting_station_id -> stations.station_id
   - booking_seats.seat_id -> seats.seat_id
   - booking_meals.meal_id -> meals.meal_id
   
   Rationale: Cannot delete parent if child records exist (data integrity)

CONSTRAINT ENFORCEMENT ORDER:
1. NOT NULL constraints
2. CHECK constraints
3. UNIQUE constraints
4. FOREIGN KEY constraints
5. TRIGGER-based constraints

PERFORMANCE IMPACT:
- Foreign key constraints require indexes on both sides
- Check constraints are evaluated on INSERT/UPDATE
- Triggers add overhead but ensure complex business rules
- Consider disabling constraints during bulk imports
*/

-- ============================================================================
-- END OF CONSTRAINTS
-- ============================================================================
