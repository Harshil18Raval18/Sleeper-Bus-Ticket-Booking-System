# Database Schema Documentation

This directory contains SQL scripts for the Sleeper Bus Ticket Booking System database.

## Overview

The database schema is designed for PostgreSQL and includes:
- 8 core tables (passengers, stations, seats, meals, bookings, and junction tables)
- Comprehensive indexes for performance optimization
- Foreign key constraints for referential integrity
- Check constraints for business rule validation
- Triggers for complex validation and audit trails
- Helper functions and views

## Requirements

- PostgreSQL 12.0 or higher
- UUID extension (`uuid-ossp`)
- Optional: `pg_stat_statements` extension for query monitoring

## Files

### Core Schema Files

1. **schema.sql** - Main schema definition
   - Creates all 8 tables
   - Defines primary keys and basic constraints
   - Creates helper functions and views
   - Includes triggers for audit fields

2. **indexes.sql** - Performance indexes
   - Creates indexes for all common query patterns
   - Includes partial indexes for filtered queries
   - Adds full-text search indexes
   - Documents index usage patterns

3. **constraints.sql** - Referential integrity and business rules
   - Defines all foreign key relationships
   - Adds check constraints for data validation
   - Creates triggers for complex business rules
   - Prevents double-booking via triggers

4. **migrate.sql** - Complete migration script
   - Runs all schema files in correct order
   - Tracks migration history
   - Verifies schema creation
   - Provides setup instructions

## Database Tables

### Core Tables

1. **passengers** - Passenger information
   - `passenger_id` (UUID, PK)
   - `name`, `email`, `phone`
   - Unique constraint on email

2. **stations** - Bus route stations (Ahmedabad → Mumbai)
   - `station_id` (UUID, PK)
   - `name`, `sequence_number`, `distance_from_start`, `estimated_arrival_time`
   - Unique constraints on name and sequence

3. **seats** - Seat inventory
   - `seat_id` (UUID, PK)
   - `seat_number`, `position` (upper/lower/side), `base_price`
   - Unique constraint on seat_number

4. **meals** - Available meal options
   - `meal_id` (UUID, PK)
   - `name`, `description`, `price`, `category`, `available`
   - Categories: vegetarian, non-vegetarian, vegan

5. **bookings** - Booking records
   - `booking_id` (UUID, PK)
   - `passenger_id` (FK), `boarding_station_id` (FK), `alighting_station_id` (FK)
   - `travel_date`, `total_amount`, `status`
   - Status: pending, confirmed, cancelled

### Junction Tables

6. **booking_seats** - Many-to-many: bookings ↔ seats
   - Composite PK: (`booking_id`, `seat_id`)

7. **booking_meals** - Many-to-many: bookings ↔ meals
   - Composite PK: (`booking_id`, `meal_id`)
   - Includes `quantity` field

8. **seat_reservations** - Temporary seat holds (10-minute expiry)
   - `reservation_id` (UUID, PK)
   - `seat_id` (FK), `travel_date`, `boarding_station_id` (FK), `alighting_station_id` (FK)
   - `expires_at` timestamp

## Setup Instructions

### Option 1: Complete Migration (Recommended)

Run the migration script to set up everything:

```bash
psql -U your_user -d your_database -f database/migrate.sql
```

This will:
1. Enable required extensions
2. Create all tables
3. Create all indexes
4. Add all constraints
5. Verify the schema
6. Display migration results

### Option 2: Step-by-Step Setup

Run each script individually:

```bash
# 1. Create tables
psql -U your_user -d your_database -f database/schema.sql

# 2. Create indexes
psql -U your_user -d your_database -f database/indexes.sql

# 3. Add constraints
psql -U your_user -d your_database -f database/constraints.sql
```

### Option 3: Using Docker

If using Docker Compose:

```bash
# The schema will be automatically loaded from docker-entrypoint-initdb.d/
docker-compose up -d postgres
```

## Verification

After running the migration, verify the setup:

```sql
-- Check all tables exist
SELECT table_name 
FROM information_schema.tables 
WHERE table_schema = 'public' 
AND table_type = 'BASE TABLE'
ORDER BY table_name;

-- Check indexes
SELECT tablename, indexname 
FROM pg_indexes 
WHERE schemaname = 'public'
ORDER BY tablename, indexname;

-- Check constraints
SELECT table_name, constraint_name, constraint_type
FROM information_schema.table_constraints
WHERE table_schema = 'public'
ORDER BY table_name, constraint_type;

-- Check migration history
SELECT * FROM schema_migrations ORDER BY applied_at DESC;
```

## Key Features

### Referential Integrity

All foreign key relationships are properly defined with appropriate CASCADE/RESTRICT behaviors:

- **CASCADE DELETE**: When a passenger is deleted, their bookings are also deleted
- **RESTRICT DELETE**: Cannot delete a station or seat that has active bookings

### Performance Optimization

Critical indexes for common queries:
- `idx_bookings_date_status` - Seat availability queries
- `idx_booking_seats_seat` - Finding bookings for a seat
- `idx_seat_reservations_active` - Active reservation checks
- `idx_bookings_passenger_status` - Passenger booking history

### Business Rule Validation

Enforced via check constraints and triggers:
- Alighting station must come after boarding station
- Travel date must be in the future
- Booking status transitions are validated
- Prevents double-booking of seats for overlapping segments
- Email and phone format validation

### Audit Trail

All tables include:
- `created_at` timestamp (immutable)
- `updated_at` timestamp (auto-updated via trigger)
- Triggers prevent modification of audit fields

## Helper Functions

### is_seat_available()

Check if a seat is available for a route segment:

```sql
SELECT is_seat_available(
    'seat-uuid',
    '2026-02-01',
    1,  -- boarding sequence
    5   -- alighting sequence
);
```

### cleanup_expired_reservations()

Remove expired seat reservations:

```sql
SELECT cleanup_expired_reservations();
-- Returns: number of deleted reservations
```

### get_booking_statistics()

Get booking statistics for a date:

```sql
SELECT * FROM get_booking_statistics('2026-02-01');
-- Returns: total_bookings, confirmed_bookings, revenue, occupancy_rate, etc.
```

## Views

### active_bookings_view

Consolidated view of active bookings with passenger and station details:

```sql
SELECT * FROM active_bookings_view
WHERE travel_date = '2026-02-01'
ORDER BY created_at DESC;
```

## Maintenance

### Regular Maintenance Tasks

```sql
-- Update table statistics (run weekly)
ANALYZE passengers;
ANALYZE stations;
ANALYZE seats;
ANALYZE meals;
ANALYZE bookings;
ANALYZE booking_seats;
ANALYZE booking_meals;
ANALYZE seat_reservations;

-- Vacuum tables (run weekly)
VACUUM ANALYZE bookings;
VACUUM ANALYZE booking_seats;
VACUUM ANALYZE seat_reservations;

-- Check index usage
SELECT 
    schemaname,
    tablename,
    indexname,
    idx_scan AS scans,
    pg_size_pretty(pg_relation_size(indexrelid)) AS size
FROM pg_stat_user_indexes
WHERE schemaname = 'public'
ORDER BY idx_scan ASC;

-- Find unused indexes (consider dropping)
SELECT 
    schemaname,
    tablename,
    indexname
FROM pg_stat_user_indexes
WHERE schemaname = 'public'
AND idx_scan = 0
AND indexrelname NOT LIKE '%_pkey';
```

### Cleanup Expired Reservations

Set up a cron job or scheduled task to run every minute:

```sql
SELECT cleanup_expired_reservations();
```

Or use pg_cron extension:

```sql
-- Install pg_cron extension
CREATE EXTENSION pg_cron;

-- Schedule cleanup job (every minute)
SELECT cron.schedule(
    'cleanup-expired-reservations',
    '* * * * *',
    'SELECT cleanup_expired_reservations();'
);
```

## Performance Tips

1. **Seat Availability Queries**
   - Use `idx_bookings_date_stations` for filtering
   - Cache results in Redis for 60 seconds
   - Invalidate cache on booking creation/cancellation

2. **Booking History Queries**
   - Use `idx_bookings_passenger_status` for passenger queries
   - Limit results with pagination

3. **Reservation Management**
   - Use `idx_seat_reservations_active` for active checks
   - Run cleanup job every 1 minute

4. **Query Optimization**
   - Use `EXPLAIN ANALYZE` to check query plans
   - Monitor slow queries with `pg_stat_statements`
   - Consider partitioning `bookings` table by `travel_date` for large datasets

## Troubleshooting

### Common Issues

**Issue: Foreign key constraint violation**
```
ERROR: insert or update on table "bookings" violates foreign key constraint
```
Solution: Ensure referenced records exist before inserting

**Issue: Check constraint violation**
```
ERROR: new row for relation "bookings" violates check constraint
```
Solution: Verify data meets business rules (e.g., travel_date >= CURRENT_DATE)

**Issue: Unique constraint violation**
```
ERROR: duplicate key value violates unique constraint
```
Solution: Check for existing records with same unique values

### Reset Database

To completely reset the database:

```sql
-- Drop all tables (careful!)
DROP TABLE IF EXISTS booking_meals CASCADE;
DROP TABLE IF EXISTS booking_seats CASCADE;
DROP TABLE IF EXISTS seat_reservations CASCADE;
DROP TABLE IF EXISTS bookings CASCADE;
DROP TABLE IF EXISTS meals CASCADE;
DROP TABLE IF EXISTS seats CASCADE;
DROP TABLE IF EXISTS stations CASCADE;
DROP TABLE IF EXISTS passengers CASCADE;
DROP TABLE IF EXISTS schema_migrations CASCADE;

-- Then re-run migration
\i database/migrate.sql
```

## Security Considerations

1. **User Permissions**: Grant only necessary permissions to application users
2. **SQL Injection**: Use parameterized queries in application code
3. **Data Encryption**: Consider encrypting sensitive fields (email, phone)
4. **Audit Logging**: Enable PostgreSQL audit logging for compliance
5. **Backup Strategy**: Implement regular database backups

## Next Steps

After setting up the schema:

1. Load seed data: `psql -d your_db -f database/seed_data.sql` (when available)
2. Configure application database connection in `.env`
3. Run application: `python app/main.py`
4. Run tests: `pytest tests/`

## Support

For issues or questions:
- Check PostgreSQL logs: `/var/log/postgresql/`
- Review constraint violations in application logs
- Use `EXPLAIN ANALYZE` for query performance issues
- Consult the design document: `.kiro/specs/sleeper-bus-booking/design.md`

## References

- PostgreSQL Documentation: https://www.postgresql.org/docs/
- SQLAlchemy ORM: https://docs.sqlalchemy.org/
- Database Design Best Practices: See design.md
