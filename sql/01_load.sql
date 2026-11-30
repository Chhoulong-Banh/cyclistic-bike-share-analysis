/*
 01_load.sql — Tables for the raw data load.

 Phase:        Prepare
 Run by:       scripts/00_setup_db.py (or paste into a query window)
 Run order:    after sql/00_schemas.sql; before scripts/02_load_raw.py
 Re-run safe:  yes — every object uses IF NOT EXISTS; existing data is never changed
 Touches:      schema "raw" only. v1 tables in other schemas are not affected.

 Duplicates:   a unique index on (src_file, ride_id) makes the database itself refuse
               the same trip from the same file twice — even from a manual INSERT.
               Trips repeated ACROSS files (R3: 211 May/Jun 2024) are part of the source
               and are kept in raw; they are handled in clean (rule C2).
 Time zones:   trip times (started_at, ended_at) = Chicago local time, stored as text here.
               Audit times (loaded_at, logged_at) = timestamptz: stored as an absolute moment,
               shown in the viewer's zone (DB_TIMEZONE, e.g. Australia/Melbourne).

 Design rule:  raw = exactly as delivered. Every source column is stored as TEXT and no
               rows are changed or removed. Typing and cleaning happen in Process, where
               every change is counted.
*/

-- ---------------------------------------------------------------------------
-- raw.trips: one row per trip, as in the source CSV files
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS raw.trips (
    -- 13 source columns, same names and order as the CSV header (checked by R2)
    ride_id            TEXT,   -- trip key (one trip, NOT one rider)
    rideable_type      TEXT,   -- classic_bike / electric_bike / electric_scooter
    started_at         TEXT,   -- Chicago local time; kept as text, parsed in Process
    ended_at           TEXT,
    start_station_name TEXT,   -- often blank for e-bikes/scooters (R8)
    start_station_id   TEXT,   -- re-coded in 2025 (R9): use name as key
    end_station_name   TEXT,
    end_station_id     TEXT,
    start_lat          TEXT,
    start_lng          TEXT,
    end_lat            TEXT,
    end_lng            TEXT,
    member_casual      TEXT,   -- member / casual

    -- Lineage columns added by the loader
    src_file           TEXT        NOT NULL,              -- e.g. 202512-divvy-tripdata.csv
    loaded_at          TIMESTAMPTZ NOT NULL DEFAULT now() -- audit time: when this row was loaded
);

-- ---------------------------------------------------------------------------
-- raw.load_log: one row per load attempt — the reconciliation evidence
-- (rows in the CSV vs rows in the table, compared with R1)
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS raw.load_log (
    log_id        BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    src_file      TEXT        NOT NULL,
    csv_rows      BIGINT,                 -- data rows read from the file (header excluded)
    rows_loaded   BIGINT,                 -- rows in raw.trips for this file after the load
    status        TEXT        NOT NULL
                  CHECK (status IN ('ok', 'mismatch', 'failed')),
    error_type    TEXT,                   -- error class only; full messages may hold host names
    seconds       NUMERIC(10, 1),         -- load time, to watch B1ms CPU credits
    logged_at     TIMESTAMPTZ NOT NULL DEFAULT now()  -- audit time (absolute; shown in DB_TIMEZONE)
);

-- ---------------------------------------------------------------------------
-- Duplicate guard + fast lookup by file
-- UNIQUE (src_file, ride_id): the same trip cannot be stored twice from the same file.
-- src_file is the first column, so this index also speeds up the loader's
-- "delete / count rows of this file" queries.
-- On an already-loaded table, the first run builds the index (a few minutes on a small server).
-- ---------------------------------------------------------------------------
CREATE UNIQUE INDEX IF NOT EXISTS trips_src_file_ride_id_uq ON raw.trips (src_file, ride_id);
DROP INDEX IF EXISTS raw.trips_src_file_idx;   -- older non-unique index, replaced by the one above
