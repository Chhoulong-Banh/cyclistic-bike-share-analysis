-- database: DB_NAME
/*
 05_db_size.sql — How much storage does the database use, per schema?

 Phase:        Prepare (O4 storage check); re-run before big builds
 Run:          by hand, any time (see Database: two ways)
 Database:     your project database. Line 1 'DB_NAME' = the DB_NAME in private/.env
               (this project: demo_db; write a literal name instead to pin one).
               PostgreSQL has no USE statement, so pick ONE way:
                 A) Terminal:  python scripts/run_sql.py sql/checks/05_db_size.sql
                    (connects to the database from line 1 by itself; read-only)
                 B) VS Code:   right-click your project database (e.g. demo_db) -> New Query ->
                               paste this whole file -> Run
                    (if the window is on another database, the guard below STOPS it)
 Read-only:    yes — SELECT queries + a guard that only reads the database name; changes nothing
 Context:      Azure B1ms, 32 GiB storage. Before the v2 load: v1 schemas ~4.9 GB.
 Result recorded in: MASTER_PLAN Decision Log / charter §9 (O4), on 2026-11-30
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

-- 1. Whole database
SELECT pg_size_pretty(pg_database_size(current_database())) AS database_size;

-- 2. Per schema: number of tables and total size (tables + indexes)
SELECT table_schema,
       count(*) AS tables,
       pg_size_pretty(sum(pg_total_relation_size(
           quote_ident(table_schema) || '.' || quote_ident(table_name)))) AS size
FROM information_schema.tables
WHERE table_schema NOT IN ('pg_catalog', 'information_schema')
GROUP BY 1
ORDER BY 1;
-- Example (actual run, 2026-11-30, BEFORE the v2 load — v1 tables only):
--   audit 1 table 112 kB | public 11 tables 2415 MB | quarantine 1 table 120 kB | stg 1 table 2453 MB
--   (after the v2 load, raw / ref / clean appear as well)
