/*
 01_load.sql — Tables for the raw data load.

 Phase:        Prepare
 Run by:       scripts/00_setup_db.py (or paste into a query window)
 Run order:    before scripts/02_load_raw.py
 Re-run safe:  yes — every object uses IF NOT EXISTS; existing data is never changed
 Touches:      schema "raw" only. v1 tables in other schemas are not affected.

 Design rule:  raw = exactly as delivered. Every source column is stored as TEXT and no
               rows are changed or removed. Typing and cleaning happen in Process, where
               every change is counted.
*/

-- ---------------------------------------------------------------------------
-- Schema: keeps v2 raw data separate from v1 tables (public, stg) and later stages
-- ---------------------------------------------------------------------------
CREATE SCHEMA IF NOT EXISTS raw;

-- ---------------------------------------------------------------------------
-- raw.trips: one row per trip, as in the source CSV files
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS raw.trips (
    -- 13 source columns, same names and order as the CSV header (checked by R2)
    ride_id            TEXT,   -- trip key (one trip, NOT one rider)
    rideable_type      TEXT,   -- classic_bike / electric_bike / electric_scooter
    started_at         TEXT,   -- kept as text: parsed to timestamp in Process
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
    loaded_at          TIMESTAMPTZ NOT NULL DEFAULT now() -- when this row was loaded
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
    logged_at     TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ---------------------------------------------------------------------------
-- Index: lets the loader delete and count one file's rows quickly
-- ---------------------------------------------------------------------------
CREATE INDEX IF NOT EXISTS trips_src_file_idx ON raw.trips (src_file);
