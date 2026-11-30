/*
 03_clean.sql — Build the clean trip table from raw.trips + ref.station_map (rules C1–C8).

 Phase:        Process
 Run by:       scripts/03_clean.py (prints the reconciliation and checks it adds up)
 Run order:    after the raw load (all 24 files) and sql/02_ref_station_map.sql
 Re-run safe:  yes — drops and rebuilds the clean objects; nothing can be inserted twice
 Reads:        raw.trips, ref.station_map (never changed)
 Touches:      schema "clean" only (created by sql/00_schemas.sql)

 Design
 - clean.trips_all : EVERY raw row, typed, with its exclusion reason (NULL = kept).
                     Excluded rows stay inspectable — nothing disappears silently.
 - clean.trips     : view of kept rows only. Use this for all analysis.
 - clean.rule_log  : reconciliation — rows removed per rule, split casual / member.
                     raw rows = sum(removed) + clean rows, checked by scripts/03_clean.py.

 Time zones
 - started_at / ended_at and everything derived from them (hour, day, month, season) are
   CHICAGO LOCAL time, stored as TIMESTAMP WITHOUT TIME ZONE so no session setting can shift them.
 - built_at is audit time (timestamptz), shown in the viewer's zone (DB_TIMEZONE).

 Rules (approved 2026-11-30, see MASTER_PLAN Decision Log)
   C1  exclude e-scooters                                   (scope)
   C2  keep one copy of duplicate ride_id (earliest file)   (R3: May/Jun 2024 overlap)
   C3  keep 1 min <= ride_length <= 24 h                    (R4, R6, R7)
   C4  text -> types (timestamps, coordinates)              (R4: all timestamps parse)
   C5  month from started_at, not from the file             (R10)
   C6  station NAME is the key; IDs kept but not used       (R9: IDs re-coded in 2025)
   C7  blank stations kept, flagged has_start/end_station   (R8: H2 uses the flagged subset)
   C8  exclude trips starting or ending at a station with action = 'exclude'
       in ref.station_map (depots, warehouses) — no station names in this file
 Exclusions are applied in order C1 -> C2 -> C3 -> C8: a row gets the FIRST reason that applies,
 so each removed row is counted exactly once.
*/

-- Re-run: remove previous build (view first, it depends on the table)
DROP VIEW  IF EXISTS clean.trips;
DROP TABLE IF EXISTS clean.trips_all;
DROP TABLE IF EXISTS clean.rule_log;

-- ---------------------------------------------------------------------------
-- C2 helper: ride_ids that appear more than once, and which file to keep
-- (the earliest file = the trip's start month under the pre-June-2024 filing rule)
-- ---------------------------------------------------------------------------
CREATE TEMP TABLE dup_keep AS
SELECT ride_id, min(src_file) AS keep_file
FROM raw.trips
GROUP BY ride_id
HAVING count(*) > 1;

-- ---------------------------------------------------------------------------
-- clean.trips_all: every raw row, typed (C4), with derived fields and exclusion reason
-- ---------------------------------------------------------------------------
CREATE TABLE clean.trips_all AS
WITH typed AS (
    SELECT
        r.ride_id,
        r.rideable_type,
        r.member_casual,
        -- C4: timestamps. R4 showed every value parses, so a direct cast is safe.
        --     Chicago local time, WITHOUT time zone on purpose (data_notes §5): never converted.
        r.started_at::timestamp                         AS started_at,
        r.ended_at::timestamp                           AS ended_at,
        -- C6: names are the station key; IDs kept for reference only.
        --     Original names kept; canonical names come from ref.station_map (same name if no decision).
        r.start_station_name,
        coalesce(ms.canonical_name, r.start_station_name) AS start_station_canonical,
        r.start_station_id,
        r.end_station_name,
        coalesce(me.canonical_name, r.end_station_name)   AS end_station_canonical,
        r.end_station_id,
        -- C4: coordinates. Not covered by R-checks, so cast defensively:
        --     a value that is not a valid number becomes NULL instead of stopping the build.
        CASE WHEN pg_input_is_valid(r.start_lat, 'double precision') THEN r.start_lat::double precision END AS start_lat,
        CASE WHEN pg_input_is_valid(r.start_lng, 'double precision') THEN r.start_lng::double precision END AS start_lng,
        CASE WHEN pg_input_is_valid(r.end_lat,   'double precision') THEN r.end_lat::double precision   END AS end_lat,
        CASE WHEN pg_input_is_valid(r.end_lng,   'double precision') THEN r.end_lng::double precision   END AS end_lng,
        r.src_file,
        -- C2: TRUE for the extra copy of a duplicated ride_id
        (d.ride_id IS NOT NULL AND r.src_file <> d.keep_file) AS is_extra_copy,
        -- C8: TRUE if either end is a station marked 'exclude' in ref.station_map
        (coalesce(ms.action, '') = 'exclude' OR coalesce(me.action, '') = 'exclude') AS is_operational
    FROM raw.trips r
    LEFT JOIN dup_keep d         ON d.ride_id = r.ride_id
    LEFT JOIN ref.station_map ms ON ms.raw_name = r.start_station_name
    LEFT JOIN ref.station_map me ON me.raw_name = r.end_station_name
)
SELECT
    t.*,
    -- ride_length in minutes (data_notes §5 definition)
    round((extract(epoch FROM t.ended_at - t.started_at) / 60.0)::numeric, 2) AS ride_length_min,
    -- C5: calendar fields from started_at, not from the source file
    date_trunc('month', t.started_at)::date          AS trip_month,
    extract(year FROM t.started_at)::int             AS trip_year,
    extract(dow  FROM t.started_at)::int + 1         AS day_of_week,   -- 1 = Sunday … 7 = Saturday
    extract(hour FROM t.started_at)::int             AS start_hour,
    (extract(dow FROM t.started_at) IN (0, 6))       AS is_weekend,
    CASE                                                               -- data_notes §5 seasons
        WHEN extract(month FROM t.started_at) IN (12, 1, 2) THEN 'Winter'
        WHEN extract(month FROM t.started_at) IN (3, 4, 5)  THEN 'Spring'
        WHEN extract(month FROM t.started_at) IN (6, 7, 8)  THEN 'Summer'
        ELSE 'Autumn'
    END                                              AS season,
    -- C7: station flags (blank stations are kept)
    (t.start_station_name IS NOT NULL AND trim(t.start_station_name) <> '') AS has_start_station,
    (t.end_station_name   IS NOT NULL AND trim(t.end_station_name)   <> '') AS has_end_station,
    -- Exclusion reason: first rule that applies, in order C1 -> C2 -> C3 -> C8; NULL = kept
    CASE
        WHEN t.rideable_type = 'electric_scooter'                  THEN 'C1 e-scooter'
        WHEN t.is_extra_copy                                       THEN 'C2 duplicate ride_id'
        WHEN t.ended_at - t.started_at < interval '1 minute'
          OR t.ended_at - t.started_at > interval '24 hours'       THEN 'C3 length outside 1 min - 24 h'
        WHEN t.is_operational                                      THEN 'C8 operational station'
    END                                              AS excluded_reason
FROM typed t;

-- ---------------------------------------------------------------------------
-- clean.trips: kept rows only — the table every analysis uses
-- ---------------------------------------------------------------------------
CREATE VIEW clean.trips AS
SELECT * FROM clean.trips_all
WHERE excluded_reason IS NULL;

-- ---------------------------------------------------------------------------
-- clean.rule_log: reconciliation raw -> each rule -> clean, split by rider type
-- ---------------------------------------------------------------------------
CREATE TABLE clean.rule_log AS
SELECT
    coalesce(excluded_reason, 'KEPT (clean.trips)')            AS step,
    count(*)                                                   AS rows,
    count(*) FILTER (WHERE member_casual = 'casual')           AS casual_rows,
    count(*) FILTER (WHERE member_casual = 'member')           AS member_rows,
    now()                                                      AS built_at   -- audit time
FROM clean.trips_all
GROUP BY 1;

-- Index for the most common filters in analysis
CREATE INDEX trips_all_kept_idx ON clean.trips_all (excluded_reason, member_casual, trip_month);

-- Refresh planner statistics after a large build
ANALYZE clean.trips_all;
