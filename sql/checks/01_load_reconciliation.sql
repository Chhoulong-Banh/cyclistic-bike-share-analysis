-- database: DB_NAME
/*
 01_load_reconciliation.sql — Did the raw load bring in every row of every file?

 Phase:        Prepare (exit check)
 Run:          after all 24 files are loaded (see Database: two ways)
 Database:     your project database. Line 1 'DB_NAME' = the DB_NAME in private/.env
               (this project: demo_db; write a literal name instead to pin one).
               PostgreSQL has no USE statement, so pick ONE way:
                 A) Terminal:  python scripts/run_sql.py sql/checks/01_load_reconciliation.sql
                    (connects to the database from line 1 by itself; read-only)
                 B) VS Code:   right-click your project database (e.g. demo_db) -> New Query ->
                               paste this whole file -> Run
                    (if the window is on another database, the guard below STOPS it)
 Read-only:    yes — SELECT queries + a guard that only reads the database name; changes nothing
 Expected:     total 11,413,562 (= R1); 24 files; every file's latest status = ok
 Result recorded in: docs/data_notes.md §8, on 2026-11-30
*/

-- Database guard: stop here unless this database holds the project tables this file needs.
-- Works for any database name — it checks the data, not the name.
DO $$
BEGIN
    IF to_regclass('raw.load_log') IS NULL THEN
        RAISE EXCEPTION 'No project tables in database "%" (raw.load_log missing) — connect to your project database (DB_NAME in private/.env) and run again.',
            current_database();
    END IF;
END $$;

-- 0. Which database am I in? Should be your project database (DB_NAME).
--    Example (actual run via run_sql.py, 2026-12-01):  running_in = demo_db
SELECT current_database() AS running_in;

-- 1. Total rows in raw (expected 11,413,562 = R1 total)
SELECT count(*) AS total_rows
FROM raw.trips;
-- Example (actual run, 2026-11-30 and 2026-12-01):  total_rows = 11,413,562

-- 2. Files and load attempts (expected 24 files; extra attempts are fine if the last one is ok)
SELECT count(DISTINCT src_file)     AS files,
       count(*)                     AS attempts,
       sum((status = 'ok')::int)    AS ok_attempts
FROM raw.load_log;
-- Example (actual run, 2026-12-01):  files = 24 | attempts = 24 | ok_attempts = 24  (each file loaded once)

-- 3. Latest attempt per file: rows in CSV vs rows loaded (compare with docs/raw_checks_results.md R1)
SELECT DISTINCT ON (src_file)
       src_file, csv_rows, rows_loaded, status, logged_at
FROM raw.load_log
ORDER BY src_file, logged_at DESC;
-- Example (actual run, 2026-12-01):
--   202401-divvy-tripdata.csv | 144,873 | 144,873 | ok | 2026-11-30 15:23:40+11:00
--   202402-divvy-tripdata.csv | 223,164 | 223,164 | ok | 2026-11-30 15:27:13+11:00   (24 rows, all ok)
--   logged_at 15:15–15:28 overlapping -> files were loaded in parallel, ~13 min wall clock
