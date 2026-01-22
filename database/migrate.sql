-- ============================================================================
-- Sleeper Bus Ticket Booking System - Database Migration Script
-- ============================================================================
-- This script sets up the complete database schema in the correct order
-- Run this script to initialize a new database or reset an existing one
-- Requirements: 7.3 (Data Persistence and Integrity)
-- ============================================================================

-- ============================================================================
-- MIGRATION METADATA
-- ============================================================================

-- Create migrations tracking table
CREATE TABLE IF NOT EXISTS schema_migrations (
    migration_id SERIAL PRIMARY KEY,
    version VARCHAR(50) NOT NULL UNIQUE,
    description TEXT,
    applied_at TIMESTAMP NOT NULL DEFAULT NOW(),
    execution_time_ms INTEGER
);

-- Record this migration
DO $$
DECLARE
    v_start_time TIMESTAMP;
    v_end_time TIMESTAMP;
    v_execution_time INTEGER;
BEGIN
    v_start_time := clock_timestamp();
    
    -- Migration version
    INSERT INTO schema_migrations (version, description)
    VALUES ('1.0.0', 'Initial schema creation with all tables, indexes, and constraints')
    ON CONFLICT (version) DO NOTHING;
    
    v_end_time := clock_timestamp();
    v_execution_time := EXTRACT(MILLISECONDS FROM (v_end_time - v_start_time));
    
    UPDATE schema_migrations 
    SET execution_time_ms = v_execution_time
    WHERE version = '1.0.0';
    
    RAISE NOTICE 'Migration 1.0.0 completed in % ms', v_execution_time;
END $$;

-- ============================================================================
-- STEP 1: ENABLE EXTENSIONS
-- ============================================================================

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_stat_statements";  -- For query performance monitoring

-- ============================================================================
-- STEP 2: CREATE TABLES
-- ============================================================================

\echo 'Creating tables...'
\i schema.sql

-- ============================================================================
-- STEP 3: CREATE INDEXES
-- ============================================================================

\echo 'Creating indexes...'
\i indexes.sql

-- ============================================================================
-- STEP 4: ADD CONSTRAINTS
-- ============================================================================

\echo 'Adding constraints...'
\i constraints.sql

-- ============================================================================
-- STEP 5: VERIFY SCHEMA
-- ============================================================================

\echo 'Verifying schema...'

DO $$
DECLARE
    v_table_count INTEGER;
    v_index_count INTEGER;
    v_constraint_count INTEGER;
    v_trigger_count INTEGER;
BEGIN
    -- Count tables
    SELECT COUNT(*) INTO v_table_count
    FROM information_schema.tables
    WHERE table_schema = 'public'
    AND table_type = 'BASE TABLE'
    AND table_name IN (
        'passengers', 'stations', 'seats', 'meals',
        'bookings', 'booking_seats', 'booking_meals', 'seat_reservations'
    );
    
    -- Count indexes
    SELECT COUNT(*) INTO v_index_count
    FROM pg_indexes
    WHERE schemaname = 'public'
    AND tablename IN (
        'passengers', 'stations', 'seats', 'meals',
        'bookings', 'booking_seats', 'booking_meals', 'seat_reservations'
    );
    
    -- Count constraints
    SELECT COUNT(*) INTO v_constraint_count
    FROM information_schema.table_constraints
    WHERE table_schema = 'public'
    AND table_name IN (
        'passengers', 'stations', 'seats', 'meals',
        'bookings', 'booking_seats', 'booking_meals', 'seat_reservations'
    );
    
    -- Count triggers
    SELECT COUNT(*) INTO v_trigger_count
    FROM information_schema.triggers
    WHERE trigger_schema = 'public'
    AND event_object_table IN (
        'passengers', 'stations', 'seats', 'meals',
        'bookings', 'booking_seats', 'booking_meals', 'seat_reservations'
    );
    
    -- Report results
    RAISE NOTICE '========================================';
    RAISE NOTICE 'Schema Verification Results:';
    RAISE NOTICE '========================================';
    RAISE NOTICE 'Tables created: % (expected: 8)', v_table_count;
    RAISE NOTICE 'Indexes created: %', v_index_count;
    RAISE NOTICE 'Constraints created: %', v_constraint_count;
    RAISE NOTICE 'Triggers created: %', v_trigger_count;
    RAISE NOTICE '========================================';
    
    IF v_table_count = 8 THEN
        RAISE NOTICE 'SUCCESS: All tables created successfully!';
    ELSE
        RAISE WARNING 'WARNING: Expected 8 tables, found %', v_table_count;
    END IF;
END $$;

-- ============================================================================
-- STEP 6: CREATE SAMPLE DATA (Optional)
-- ============================================================================

-- Uncomment the following line to load sample data
-- \i seed_data.sql

-- ============================================================================
-- STEP 7: GRANT PERMISSIONS
-- ============================================================================

-- Grant permissions to application user (adjust as needed)
-- Replace 'app_user' with your actual database user

-- GRANT CONNECT ON DATABASE your_database_name TO app_user;
-- GRANT USAGE ON SCHEMA public TO app_user;
-- GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO app_user;
-- GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO app_user;
-- GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO app_user;

-- ============================================================================
-- STEP 8: FINAL VERIFICATION
-- ============================================================================

\echo 'Running final verification...'

-- Test basic queries
SELECT 'Testing passengers table...' AS test;
SELECT COUNT(*) AS passenger_count FROM passengers;

SELECT 'Testing stations table...' AS test;
SELECT COUNT(*) AS station_count FROM stations;

SELECT 'Testing seats table...' AS test;
SELECT COUNT(*) AS seat_count FROM seats;

SELECT 'Testing meals table...' AS test;
SELECT COUNT(*) AS meal_count FROM meals;

SELECT 'Testing bookings table...' AS test;
SELECT COUNT(*) AS booking_count FROM bookings;

-- Display migration history
SELECT 'Migration History:' AS info;
SELECT version, description, applied_at, execution_time_ms 
FROM schema_migrations 
ORDER BY applied_at DESC;

-- ============================================================================
-- MIGRATION COMPLETE
-- ============================================================================

\echo '========================================';
\echo 'Database migration completed successfully!';
\echo '========================================';
\echo '';
\echo 'Next steps:';
\echo '1. Load seed data: psql -d your_db -f database/seed_data.sql';
\echo '2. Verify setup: psql -d your_db -c "SELECT * FROM stations;"';
\echo '3. Start application: python app/main.py';
\echo '';
\echo '========================================';
