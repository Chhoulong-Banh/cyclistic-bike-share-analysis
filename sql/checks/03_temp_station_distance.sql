-- database: DB_NAME
/*
 03_temp_station_distance.sql — Is a temporary dock the same place as its permanent dock?

 Phase:        Process (input to station decisions)
 Run:          by hand, any time (see Database: two ways)
 Database:     your project database. Line 1 'DB_NAME' = the DB_NAME in private/.env
               (this project: demo_db; write a literal name instead to pin one).
               PostgreSQL has no USE statement, so pick ONE way:
                 A) Terminal:  python scripts/run_sql.py sql/checks/03_temp_station_distance.sql
                    (connects to the database from line 1 by itself; read-only)
                 B) VS Code:   right-click your project database (e.g. demo_db) -> New Query ->
                               paste this whole file -> Run
                    (if the window is on another database, the guard below STOPS it)
 Read-only:    yes — SELECT queries + a guard that only reads the database name; changes nothing
 Rule:         merge names only if the docks are <= 200 m apart (MASTER_PLAN Decision Log)
 Method:       average start coordinates per station name; flat-earth distance
               (111,000 m per degree, longitude scaled by cos(latitude)) — accurate enough at this scale.
 Note:         the 2026-11-30 run used a plain cast; this version also skips non-numeric
               coordinates (none exist in this data, so the result is the same).
 Result recorded in: docs/data_notes.md §5b and ref.station_map, on 2026-11-30
               (2 temporary names had no permanent match; Kildare Ave was 448 m away → no merges)
*/

-- Database guard: stop here unless this database holds the project tables this file needs.
-- Works for any database name — it checks the data, not the name.
DO $$
BEGIN
    IF to_regclass('raw.trips') IS NULL THEN
        RAISE EXCEPTION 'No project tables in database "%" (raw.trips missing) — connect to your project database (DB_NAME in private/.env) and run again.',
            current_database();
    END IF;
END $$;

-- 0. Which database am I in? Should be your project database (DB_NAME).
--    This project:  running_in = demo_db
SELECT current_database() AS running_in;

WITH s AS (
    SELECT start_station_name           AS name,
           -- invalid numbers are skipped (same safety net as sql/03_clean.sql), not a crash
           avg(CASE WHEN pg_input_is_valid(start_lat, 'double precision') THEN start_lat::float END) AS lat,
           avg(CASE WHEN pg_input_is_valid(start_lng, 'double precision') THEN start_lng::float END) AS lng,
           count(*)                     AS trips
    FROM raw.trips
    WHERE start_station_name IS NOT NULL
    GROUP BY 1
)
SELECT t.name   AS temp_name,
       t.trips,
       p.name   AS permanent_name,           -- NULL = no permanent name in the data
       p.trips  AS perm_trips,
       round((111000 * sqrt(power(t.lat - p.lat, 2)
             + power((t.lng - p.lng) * cos(radians(t.lat)), 2)))::numeric) AS metres_apart
FROM s t
LEFT JOIN s p
       ON p.name = trim(regexp_replace(t.name, '\s*\((Temp|.*TEMPORARY)\)\s*$', '', 'i'))
WHERE t.name ~* '\((temp|.*temporary)\)'
ORDER BY t.trips DESC;
-- Example (actual run, 2026-11-30):
--   temp_name                                               | trips | permanent_name        | perm_trips | metres_apart
--   Franklin St & Adams St (Temp)                           | 12895 | NULL                  | NULL       | NULL   -> keep, nothing to merge
--   Wood St & Taylor St (Temp)                              | 11549 | NULL                  | NULL       | NULL   -> keep, nothing to merge
--   Kildare Ave & 85th St (Kostner Ave & 87th St TEMPORARY) |    57 | Kildare Ave & 85th St | 22         | 448    -> keep separate (> 200 m)
