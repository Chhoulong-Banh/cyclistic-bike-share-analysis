-- 01_load.sql — Prepare: tables for the raw load. Run once before scripts/02_load_raw.py.
-- Raw = exactly as delivered: every source column stored as text, no rows changed or removed.
-- Safe to re-run (IF NOT EXISTS). v1 tables in other schemas are not touched.

CREATE SCHEMA IF NOT EXISTS raw;

CREATE TABLE IF NOT EXISTS raw.trips (
    ride_id            text,
    rideable_type      text,
    started_at         text,
    ended_at           text,
    start_station_name text,
    start_station_id   text,
    end_station_name   text,
    end_station_id     text,
    start_lat          text,
    start_lng          text,
    end_lat            text,
    end_lng            text,
    member_casual      text,
    src_file           text        NOT NULL,              -- source file name, e.g. 202512-divvy-tripdata.csv
    loaded_at          timestamptz NOT NULL DEFAULT now()
);

-- One row per load attempt: the reconciliation evidence (CSV rows vs rows loaded).
CREATE TABLE IF NOT EXISTS raw.load_log (
    log_id        bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    src_file      text        NOT NULL,
    csv_rows      bigint,
    rows_loaded   bigint,
    status        text        NOT NULL CHECK (status IN ('ok', 'mismatch', 'failed')),
    error_type    text,
    seconds       numeric(10,1),
    logged_at     timestamptz NOT NULL DEFAULT now()
);

-- Used by the loader to delete/count one file's rows quickly.
CREATE INDEX IF NOT EXISTS trips_src_file_idx ON raw.trips (src_file);
