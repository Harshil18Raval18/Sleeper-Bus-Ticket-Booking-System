-- ============================================================================
-- Sleeper Bus Ticket Booking System - Performance Indexes
-- ============================================================================
-- This script creates additional performance indexes for optimizing queries
-- Requirements: 7.3 (Data Persistence and Integrity)
-- ============================================================================

-- ============================================================================
-- PASSENGERS TABLE INDEXES
-- ============================================================================

-- Index for email lookups (login, duplicate check)
CREATE INDEX IF NOT EXISTS idx_passengers_email ON passengers(email);

-- Index for phone lookups
CREATE INDEX IF NOT EXISTS idx_passengers_phone ON passengers(phone);

-- Index for recent passengers (sorted by creation date)
CREATE INDEX IF NOT EXISTS idx_passengers_created_at ON passengers(created_at DESC);

-- Partial index for active passengers (those with confirmed bookings)
CREATE INDEX IF NOT EXISTS idx_passengers_with_bookings ON passengers(passenger_id)
WHERE EXISTS (
    SELECT 1 FROM bookings 
    WHERE bookings.passenger_id = passengers.passenger_id 
    AND bookings.status = 'confirmed'
);

-- ============================================================================
-- STATIONS TABLE INDEXES
-- ============================================================================

-- Unique index for station sequence (ensures no duplicate sequences)
CREATE UNIQUE INDEX IF NOT EXISTS idx_stations_sequence ON stations(sequence_number);

-- Index for station name lookups
CREATE INDEX IF NOT EXISTS idx_stations_name ON stations(name);

-- Index for distance-based queries
CREATE INDEX IF NOT EXISTS idx_stations_distance ON stations(distance_from_start);

-- ============================================================================
-- SEATS TABLE INDEXES
-- ============================================================================

-- Unique index for seat numbers (ensures no duplicate seat numbers)
CREATE UNIQUE INDEX IF NOT EXISTS idx_seats_number ON seats(seat_number);

-- Index for filtering by seat position
CREATE INDEX IF NOT EXISTS idx_seats_position ON seats(position);

-- Index for price-based queries
CREATE INDEX IF NOT EXISTS idx_seats_price ON seats(base_price);

-- Composite index for position and price (common query pattern)
CREATE INDEX IF NOT EXISTS idx_seats_position_price ON seats(position, base_price);

-- ============================================================================
-- MEALS TABLE INDEXES
-- ============================================================================

-- Index for filtering by meal category
CREATE INDEX IF NOT EXISTS idx_meals_category ON meals(category);

-- Index for filtering available meals
CREATE INDEX IF NOT EXISTS idx_meals_available ON meals(available);

-- Index for price-based queries
CREATE INDEX IF NOT EXISTS idx_meals_price ON meals(price);

-- Composite index for available meals by category (common query)
CREATE INDEX IF NOT EXISTS idx_meals_available_category ON meals(available, category)
WHERE available = TRUE;

-- ============================================================================
-- BOOKINGS TABLE INDEXES (CRITICAL FOR PERFORMANCE)
-- ============================================================================

-- Index for passenger's booking history
CREATE INDEX IF NOT EXISTS idx_bookings_passenger ON bookings(passenger_id);

-- Index for date-based queries (most common filter)
CREATE INDEX IF NOT EXISTS idx_bookings_date ON bookings(travel_date);

-- Index for status filtering
CREATE INDEX IF NOT EXISTS idx_bookings_status ON bookings(status);

-- Index for boarding station queries
CREATE INDEX IF NOT EXISTS idx_bookings_boarding_station ON bookings(boarding_station_id);

-- Index for alighting station queries
CREATE INDEX IF NOT EXISTS idx_bookings_alighting_station ON bookings(alighting_station_id);

-- Index for recent bookings
CREATE INDEX IF NOT EXISTS idx_bookings_created_at ON bookings(created_at DESC);

-- Composite index for passenger's active bookings (very common query)
CREATE INDEX IF NOT EXISTS idx_bookings_passenger_status ON bookings(passenger_id, status);

-- Composite index for date and status (seat availability queries)
CREATE INDEX IF NOT EXISTS idx_bookings_date_status ON bookings(travel_date, status);

-- Composite index for route segment queries (seat availability)
CREATE INDEX IF NOT EXISTS idx_bookings_date_stations ON bookings(
    travel_date, 
    boarding_station_id, 
    alighting_station_id
) WHERE status IN ('confirmed', 'pending');

-- Partial index for confirmed bookings only
CREATE INDEX IF NOT EXISTS idx_bookings_confirmed ON bookings(booking_id, travel_date)
WHERE status = 'confirmed';

-- Partial index for pending bookings (payment processing)
CREATE INDEX IF NOT EXISTS idx_bookings_pending ON bookings(booking_id, created_at)
WHERE status = 'pending';

-- Index for cancelled bookings (refund processing)
CREATE INDEX IF NOT EXISTS idx_bookings_cancelled ON bookings(booking_id, cancelled_at)
WHERE status = 'cancelled';

-- ============================================================================
-- BOOKING_SEATS TABLE INDEXES (CRITICAL FOR SEAT AVAILABILITY)
-- ============================================================================

-- Index for finding all bookings for a seat (seat availability check)
CREATE INDEX IF NOT EXISTS idx_booking_seats_seat ON booking_seats(seat_id);

-- Index for finding all seats in a booking
CREATE INDEX IF NOT EXISTS idx_booking_seats_booking ON booking_seats(booking_id);

-- Composite index for seat availability queries with booking status
-- This is a covering index that includes booking information
CREATE INDEX IF NOT EXISTS idx_booking_seats_seat_with_booking ON booking_seats(seat_id, booking_id)
INCLUDE (created_at);

-- ============================================================================
-- BOOKING_MEALS TABLE INDEXES
-- ============================================================================

-- Index for finding all bookings for a meal (meal popularity analysis)
CREATE INDEX IF NOT EXISTS idx_booking_meals_meal ON booking_meals(meal_id);

-- Index for finding all meals in a booking
CREATE INDEX IF NOT EXISTS idx_booking_meals_booking ON booking_meals(booking_id);

-- Index for quantity-based queries (high-volume meal orders)
CREATE INDEX IF NOT EXISTS idx_booking_meals_quantity ON booking_meals(quantity)
WHERE quantity > 1;

-- ============================================================================
-- SEAT_RESERVATIONS TABLE INDEXES (CRITICAL FOR RESERVATION MANAGEMENT)
-- ============================================================================

-- Index for expiry-based cleanup (background job)
CREATE INDEX IF NOT EXISTS idx_seat_reservations_expiry ON seat_reservations(expires_at);

-- Index for seat-based queries (checking if seat is reserved)
CREATE INDEX IF NOT EXISTS idx_seat_reservations_seat ON seat_reservations(seat_id);

-- Index for date-based queries
CREATE INDEX IF NOT EXISTS idx_seat_reservations_date ON seat_reservations(travel_date);

-- Composite index for seat availability checks
CREATE INDEX IF NOT EXISTS idx_seat_reservations_seat_date ON seat_reservations(
    seat_id, 
    travel_date
);

-- Partial index for active reservations only (most common query)
CREATE INDEX IF NOT EXISTS idx_seat_reservations_active ON seat_reservations(
    seat_id,
    travel_date,
    boarding_station_id,
    alighting_station_id,
    expires_at
) WHERE expires_at > NOW();

-- Index for station-based reservation queries
CREATE INDEX IF NOT EXISTS idx_seat_reservations_stations ON seat_reservations(
    boarding_station_id,
    alighting_station_id
);

-- ============================================================================
-- FULL-TEXT SEARCH INDEXES (Optional - for advanced search)
-- ============================================================================

-- Full-text search on passenger names
CREATE INDEX IF NOT EXISTS idx_passengers_name_fts ON passengers 
USING gin(to_tsvector('english', name));

-- Full-text search on station names
CREATE INDEX IF NOT EXISTS idx_stations_name_fts ON stations 
USING gin(to_tsvector('english', name));

-- Full-text search on meal names and descriptions
CREATE INDEX IF NOT EXISTS idx_meals_search_fts ON meals 
USING gin(to_tsvector('english', name || ' ' || COALESCE(description, '')));

-- ============================================================================
-- STATISTICS AND MAINTENANCE
-- ============================================================================

-- Update table statistics for query planner
ANALYZE passengers;
ANALYZE stations;
ANALYZE seats;
ANALYZE meals;
ANALYZE bookings;
ANALYZE booking_seats;
ANALYZE booking_meals;
ANALYZE seat_reservations;

-- ============================================================================
-- INDEX USAGE MONITORING QUERY
-- ============================================================================
-- Run this query to monitor index usage and identify unused indexes

/*
SELECT 
    schemaname,
    tablename,
    indexname,
    idx_scan AS index_scans,
    idx_tup_read AS tuples_read,
    idx_tup_fetch AS tuples_fetched,
    pg_size_pretty(pg_relation_size(indexrelid)) AS index_size
FROM pg_stat_user_indexes
WHERE schemaname = 'public'
ORDER BY idx_scan ASC, tablename;
*/

-- ============================================================================
-- PERFORMANCE RECOMMENDATIONS
-- ============================================================================

/*
PERFORMANCE TIPS:

1. SEAT AVAILABILITY QUERIES:
   - Use idx_bookings_date_stations for filtering by date and route
   - Use idx_booking_seats_seat for checking seat bookings
   - Use idx_seat_reservations_active for checking active reservations

2. BOOKING HISTORY QUERIES:
   - Use idx_bookings_passenger_status for passenger's active bookings
   - Use idx_bookings_date for date-range queries

3. RESERVATION CLEANUP:
   - Use idx_seat_reservations_expiry for finding expired reservations
   - Run cleanup job every 1 minute

4. CACHE STRATEGY:
   - Cache seat availability results for 60 seconds
   - Invalidate cache on booking creation/cancellation
   - Use Redis for caching

5. QUERY OPTIMIZATION:
   - Use EXPLAIN ANALYZE to check query plans
   - Monitor slow queries with pg_stat_statements
   - Consider partitioning bookings table by travel_date for large datasets

6. MAINTENANCE:
   - Run VACUUM ANALYZE weekly
   - Monitor index bloat
   - Rebuild indexes if fragmentation > 30%
*/

-- ============================================================================
-- END OF INDEXES
-- ============================================================================
