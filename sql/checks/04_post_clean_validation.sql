-- database: DB_NAME
/*
 04_post_clean_validation.sql — Are the clean rows right, not just the counts?

 Phase:        Process (sign-off)
 Run:          after scripts/03_clean.py (see Database: two ways)
 Database:     your project database. Line 1 'DB_NAME' = the DB_NAME in private/.env
               (this project: demo_db; write a literal name instead to pin one).
               PostgreSQL has no USE statement, so pick ONE way:
                 A) Terminal:  python scripts/run_sql.py sql/checks/04_post_clean_validation.sql
                    (connects to the database from line 1 by itself; read-only)
                 B) VS Code:   right-click your project database (e.g. demo_db) -> New Query ->
                               paste this whole file -> Run
                    (if the window is on another database, the guard below STOPS it)
 Read-only:    yes — SELECT queries + a guard that only reads the database name; changes nothing
 Expected:     part 1 — every count 0, years = 2024, 2025
               part 2 — clean start = raw start; day_of_week matches weekday (1 = Sun … 7 = Sat)
 Result recorded in: docs/data_notes.md §10, on 2026-12-01
*/

-- Database guard: stop here unless this database holds the project tables this file needs.
-- Works for any database name — it checks the data, not the name.
DO $$
BEGIN
    IF to_regclass('clean.trips') IS NULL THEN
        RAISE EXCEPTION 'No project tables in database "%" (clean.trips missing) — connect to your project database (DB_NAME in private/.env) and run again.',
            current_database();
    END IF;
END $$;

-- 0. Which database am I in? Should be your project database (DB_NAME).
--    This project:  running_in = demo_db
SELECT current_database() AS running_in;

-- 1. Rule checks on the clean table: every count should be 0 (except the year list)
SELECT
    count(*) FILTER (WHERE ride_length_min < 1 OR ride_length_min > 1440)   AS bad_length,
    count(*) FILTER (WHERE rideable_type = 'electric_scooter')              AS scooters,
    count(*) FILTER (WHERE ride_id IS NULL OR started_at IS NULL
                          OR member_casual IS NULL)                         AS null_keys,
    count(*) FILTER (WHERE day_of_week NOT BETWEEN 1 AND 7)                 AS bad_day,
    count(*) - count(DISTINCT ride_id)                                      AS dup_ride_ids,
    string_agg(DISTINCT trip_year::text, ', ')                              AS years
FROM clean.trips;
-- Example (actual run, 2026-12-01):
--   bad_length 0 | scooters 0 | null_keys 0 | bad_day 0 | dup_ride_ids 0 | years 2024, 2025

-- 2. Trace-back: 5 random clean rows next to their raw row (different rows each run)
--    Also check one or two weekdays against a calendar, not only against the database.
SELECT c.ride_id, c.src_file,
       c.started_at              AS clean_start,
       r.started_at              AS raw_start,
       c.ride_length_min,
       c.day_of_week,
       to_char(c.started_at, 'Dy') AS weekday
FROM clean.trips c
JOIN raw.trips r USING (ride_id, src_file)
ORDER BY random()
LIMIT 5;
-- Example (actual run, 2026-12-01 — rows differ every run):
--   E8D351051534B0D2 | 202511-divvy-tripdata.csv | 2025-11-06 08:28:44.425 | 2025-11-06 08:28:44.425 | 2.83  | 5 | Thu
--   7E73765FA30A0C9F | 202408-divvy-tripdata.csv | 2024-08-25 13:47:09.67  | 2024-08-25 13:47:09.670 | 31.87 | 1 | Sun
