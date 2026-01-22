-- ============================================================================
-- Sleeper Bus Ticket Booking System - Database Rollback Script
-- ============================================================================
-- This script safely removes all database objects created by the migration
-- Use with caution - this will delete all data!
-- Requirements: 7.3 (Data Persistence and Integrity)
-- ============================================================================

-- ============================================================================
-- SAFETY CHECK
-- ============================================================================

DO $$
BEGIN
    RAISE NOTICE '========================================';
    RAISE NOTICE 'WARNING: DATABASE ROLLBACK';
    RAISE NOTICE '========================================';
    RAISE NOTICE 'This script will DROP all tables and data!';
    RAISE NOTICE 'Press Ctrl+C within 5 seconds to cancel...';
    RAISE NOTICE '========================================';
    
    -- Wait 5 seconds to allow cancellation
    PERFORM pg_sleep(5);
    
    RAISE NOTICE 'Proceeding with rollback...';
END $$;

-- ============================================================================
-- STEP 1: RECORD ROLLBACK IN MIGRATION HISTORY
-- ============================================================================

INSERT INTO schema_migrations (version, description)
VALUES ('1.0.0-rollback', 'Rollback of initial schema creation')
ON CONFLICT (version) DO NOTHING;

-- ============================================================================
-- STEP 2: DROP VIEWS
-- ============================================================================

\echo 'Dropping views...'

DROP VIEW IF EXISTS active_bookings_view CASCADE;

-- ============================================================================
-- STEP 3: DROP TRIGGERS
-- ============================================================================

\echo 'Dropping triggers...'

-- Audit triggers
DROP TRIGGER IF EXISTS trg_enforce_audit_passengers ON passengers CASCADE;
DROP TRIGGER IF EXISTS trg_enforce_audit_stations ON stations CASCADE;
DROP TRIGGER IF EXISTS trg_enforce_audit_seats ON seats CASCADE;
DROP TRIGGER IF EXISTS trg_enforce_audit_meals ON meals CASCADE;
DROP TRIGGER IF EXISTS trg_enforce_audit_bookings ON bookings CASCADE;

-- Update triggers
DROP TRIGGER IF EXISTS update_passengers_updated_at ON passengers CASCADE;
DROP TRIGGER IF EXISTS update_meals_updated_at ON meals CASCADE;

-- Validation triggers
DROP TRIGGER IF EXISTS trg_validate_booking_station_sequence ON bookings CASCADE;
DROP TRIGGER IF EXISTS trg_validate_reservation_station_sequence ON seat_reservations CASCADE;
DROP TRIGGER IF EXISTS trg_prevent_double_booking ON booking_seats CASCADE;

-- ============================================================================
-- STEP 4: DROP FUNCTIONS
-- ============================================================================

\echo 'Dropping functions...'

DROP FUNCTION IF EXISTS update_updated_at_column() CASCADE;
DROP FUNCTION IF EXISTS validate_station_sequence() CASCADE;
DROP FUNCTION IF EXISTS prevent_double_booking() CASCADE;
DROP FUNCTION IF EXISTS enforce_audit_fields() CASCADE;
DROP FUNCTION IF EXISTS is_seat_available(UUID, DATE, INTEGER, INTEGER) CASCADE;
DROP FUNCTION IF EXISTS cleanup_expired_reservations() CASCADE;
DROP FUNCTION IF EXISTS get_booking_statistics(DATE) CASCADE;

-- ============================================================================
-- STEP 5: DROP TABLES (in reverse dependency order)
-- ============================================================================

\echo 'Dropping tables...'

-- Drop junction tables first (they have foreign keys to other tables)
DROP TABLE IF EXISTS booking_meals CASCADE;
DROP TABLE IF EXISTS booking_seats CASCADE;
DROP TABLE IF EXISTS seat_reservations CASCADE;

-- Drop main tables
DROP TABLE IF EXISTS bookings CASCADE;
DROP TABLE IF EXISTS meals CASCADE;
DROP TABLE IF EXISTS seats CASCADE;
DROP TABLE IF EXISTS stations CASCADE;
DROP TABLE IF EXISTS passengers CASCADE;

-- ============================================================================
-- STEP 6: DROP INDEXES (if any remain)
-- ============================================================================

\echo 'Dropping any remaining indexes...'

-- Most indexes are dropped automatically with CASCADE
-- This is just a safety check

DO $$
DECLARE
    r RECORD;
BEGIN
    FOR r IN 
        SELECT indexname 
        FROM pg_indexes 
        WHERE schemaname = 'public'
        AND indexname LIKE 'idx_%'
    LOOP
        EXECUTE 'DROP INDEX IF EXISTS ' || r.indexname || ' CASCADE';
    END LOOP;
END $$;

-- ============================================================================
-- STEP 7: DROP EXTENSIONS (optional - comment out if shared with other apps)
-- ============================================================================

-- Uncomment these lines if you want to remove extensions
-- Be careful if other applications use these extensions!

-- DROP EXTENSION IF EXISTS "uuid-ossp" CASCADE;
-- DROP EXTENSION IF EXISTS "pg_stat_statements" CASCADE;

-- ============================================================================
-- STEP 8: VERIFY CLEANUP
-- ============================================================================

\echo 'Verifying cleanup...'

DO $$
DECLARE
    v_table_count INTEGER;
    v_function_count INTEGER;
    v_trigger_count INTEGER;
    v_view_count INTEGER;
BEGIN
    -- Count remaining tables
    SELECT COUNT(*) INTO v_table_count
    FROM information_schema.tables
    WHERE table_schema = 'public'
    AND table_type = 'BASE TABLE'
    AND table_name IN (
        'passengers', 'stations', 'seats', 'meals',
        'bookings', 'booking_seats', 'booking_meals', 'seat_reservations'
    );
    
    -- Count remaining functions
    SELECT COUNT(*) INTO v_function_count
    FROM pg_proc p
    JOIN pg_namespace n ON p.pronamespace = n.oid
    WHERE n.nspname = 'public'
    AND p.proname IN (
        'update_updated_at_column',
        'validate_station_sequence',
        'prevent_double_booking',
        'enforce_audit_fields',
        'is_seat_available',
        'cleanup_expired_reservations',
        'get_booking_statistics'
    );
    
    -- Count remaining triggers
    SELECT COUNT(*) INTO v_trigger_count
    FROM information_schema.triggers
    WHERE trigger_schema = 'public'
    AND event_object_table IN (
        'passengers', 'stations', 'seats', 'meals',
        'bookings', 'booking_seats', 'booking_meals', 'seat_reservations'
    );
    
    -- Count remaining views
    SELECT COUNT(*) INTO v_view_count
    FROM information_schema.views
    WHERE table_schema = 'public'
    AND table_name = 'active_bookings_view';
    
    -- Report results
    RAISE NOTICE '========================================';
    RAISE NOTICE 'Rollback Verification Results:';
    RAISE NOTICE '========================================';
    RAISE NOTICE 'Remaining tables: % (expected: 0)', v_table_count;
    RAISE NOTICE 'Remaining functions: % (expected: 0)', v_function_count;
    RAISE NOTICE 'Remaining triggers: % (expected: 0)', v_trigger_count;
    RAISE NOTICE 'Remaining views: % (expected: 0)', v_view_count;
    RAISE NOTICE '========================================';
    
    IF v_table_count = 0 AND v_function_count = 0 AND v_trigger_count = 0 AND v_view_count = 0 THEN
        RAISE NOTICE 'SUCCESS: All database objects removed successfully!';
    ELSE
        RAISE WARNING 'WARNING: Some objects may still exist';
    END IF;
END $$;

-- ============================================================================
-- STEP 9: DISPLAY MIGRATION HISTORY
-- ============================================================================

\echo 'Migration history:'

SELECT version, description, applied_at 
FROM schema_migrations 
ORDER BY applied_at DESC
LIMIT 10;

-- ============================================================================
-- ROLLBACK COMPLETE
-- ============================================================================

\echo '========================================';
\echo 'Database rollback completed!';
\echo '========================================';
\echo '';
\echo 'The database has been reset to its pre-migration state.';
\echo '';
\echo 'To re-apply the schema:';
\echo '  psql -d your_db -f database/migrate.sql';
\echo '';
\echo '========================================';

-- ============================================================================
-- OPTIONAL: DROP MIGRATION TRACKING TABLE
-- ============================================================================

-- Uncomment the following line to also remove migration history
-- DROP TABLE IF EXISTS schema_migrations CASCADE;
