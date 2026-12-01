-- database: DB_NAME
/*
 02_station_review.sql — Find station names that may be operational (depots, warehouses),
                         not customer stations.

 Phase:        Process (input to rule C8)
 Run:          by hand, any time (see Database: two ways)
 Database:     your project database. Line 1 'DB_NAME' = the DB_NAME in private/.env
               (this project: demo_db; write a literal name instead to pin one).
               PostgreSQL has no USE statement, so pick ONE way:
                 A) Terminal:  python scripts/run_sql.py sql/checks/02_station_review.sql
                    (connects to the database from line 1 by itself; read-only)
                 B) VS Code:   right-click your project database (e.g. demo_db) -> New Query ->
                               paste this whole file -> Run
                    (if the window is on another database, the guard below STOPS it)
 Read-only:    yes — SELECT queries + a guard that only reads the database name; changes nothing
 How to use:   a keyword match is NOT proof — review each name. Real decisions go into
               sql/02_ref_station_map.sql (e.g. "Public Rack - Mobile Ave" matched "mobile"
               only because of the street name, and is kept).
               scripts/03_clean.py runs the same search and lists only names with no decision yet.
 Result recorded in: docs/data_notes.md §5b and ref.station_map evidence, on 2026-11-30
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

-- Start AND end stations, combined, matching operational keywords
SELECT name, sum(n) AS trips
FROM (
    SELECT start_station_name AS name, count(*) AS n FROM raw.trips GROUP BY 1
    UNION ALL
    SELECT end_station_name, count(*) FROM raw.trips GROUP BY 1
) s
WHERE name ~* '(depot|warehouse|repair|test|base|mobile|divvy|lab|valet|hq)'
GROUP BY 1
ORDER BY 2 DESC
LIMIT 30;
-- Example (actual run, 2026-11-30):
--   Hastings St Depot LWS                 | 93   -> exclude (C8)
--   Public Rack - Mobile Ave & Archer Ave | 54   -> keep ("Mobile" is the street)
--   Hubbard St Depot                      | 47   -> exclude (C8)
--   Base - 2132 W Hubbard                 |  2   -> exclude (C8)
--   w. Chicago Warehouse                  |  1   -> exclude (C8)
--   West - Chi - Cassette Repair          |  1   -> exclude (C8)
