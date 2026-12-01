-- database: DB_NAME
/*
 04_analyse_l1.sql — Level 1: how do casual riders and members ride differently?
                     Builds two small summary tables, checks them, prints the six core
                     metrics (2025) and the H3 verdict.

 Phase:        Analyse (Level 1)
 Run:          python scripts/run_sql.py sql/04_analyse_l1.sql --allow-write
               (--allow-write is needed: this file rebuilds two tables. VS Code way B also works:
                right-click your project database -> New Query -> paste the whole file -> Run)
 Run order:    after scripts/03_clean.py
 Re-run safe:  yes — drops and rebuilds clean.l1_trip_counts and clean.l1_ride_length only.
               Everything runs in ONE transaction: if any check below fails, nothing is kept
               and the previous tables stay as they were.
 Reads:        clean.trips, clean.rule_log (never changed)
 Writes:       clean.l1_trip_counts  — trips per year x rider type x month x weekday x hour
                                       x bike type x station flags (counts only; at most 64,512 rows,
                                       40,394 in the 2026-12-01 build)
               clean.l1_ride_length  — exact ride-length quartiles per year x rider type x slice
 Expected:     every check passes (otherwise the file STOPS with the check's message);
               then 7 result tables: M1–M6 and the H3 verdict
 Time:         several minutes on Azure B1ms (two passes over ~11M rows + one check pass)
 Result recorded in: docs/analysis_results.md §1, on 2026-12-01 (Azure PostgreSQL 18.6, all checks passed)

 Design
 - Read the big table ONCE per summary, then answer every Level 1 question (and the 2024
   stability table in Level 2) from the small tables.
 - Weekend, season and commute windows are DERIVED from day_of_week / month / hour when
   queried, not stored — one definition, one place (data_notes §5).
 - Medians cannot be added up from counts, so they get their own exact table (percentile_cont).
   An approximation is not good enough: H3's duration rule is a 5-minute cut-off.
 - Hour, weekday and month come from started_at: a trip 23:50 -> 00:20 counts in hour 23.
 - All casual figures are shares of VALID casual BIKE trips (cleaning removed 5.7% of casual
   vs 2.7% of member trips, data_notes §9). Trips, never riders.
*/

-- Database guard: stop here unless this database holds the project tables this file needs.
DO $$
BEGIN
    IF to_regclass('clean.trips') IS NULL OR to_regclass('clean.rule_log') IS NULL THEN
        RAISE EXCEPTION 'No project tables in database "%" (clean.trips / clean.rule_log missing) — connect to your project database (DB_NAME in private/.env) and run again.',
            current_database();
    END IF;
END $$;

-- ---------------------------------------------------------------------------
-- 1. Build: clean.l1_trip_counts (one pass over clean.trips)
-- ---------------------------------------------------------------------------
DROP TABLE IF EXISTS clean.l1_trip_counts;

CREATE TABLE clean.l1_trip_counts AS
SELECT
    -- when (all from started_at, Chicago local time)
    trip_year,
    trip_month,                    -- first day of the month (date); season is derived from it
    day_of_week,                   -- 1 = Sunday … 7 = Saturday; weekend = 1 or 7
    start_hour,                    -- 0–23
    -- who and what
    member_casual,
    rideable_type,                 -- classic_bike / electric_bike (scooters removed by C1)
    -- station coverage (C7: blank stations kept and flagged)
    has_start_station,
    has_end_station,
    -- measure
    count(*)::bigint AS trip_count
FROM clean.trips
GROUP BY 1, 2, 3, 4, 5, 6, 7, 8;

-- ---------------------------------------------------------------------------
-- 2. Build: clean.l1_ride_length (exact quartiles, one pass over clean.trips)
--    slice_type 'all'      : every trip of that year and rider type
--               'day_type' : weekday / weekend
--               'season'   : Winter / Spring / Summer / Autumn
-- ---------------------------------------------------------------------------
DROP TABLE IF EXISTS clean.l1_ride_length;

CREATE TABLE clean.l1_ride_length AS
SELECT
    trip_year,
    member_casual,
    CASE WHEN GROUPING(is_weekend) = 0 THEN 'day_type'
         WHEN GROUPING(season)     = 0 THEN 'season'
         ELSE 'all' END                                              AS slice_type,
    CASE WHEN GROUPING(is_weekend) = 0
              THEN CASE WHEN is_weekend THEN 'Weekend' ELSE 'Weekday' END
         WHEN GROUPING(season) = 0 THEN season
         ELSE 'All trips' END                                        AS slice,
    count(*)::bigint                                                 AS trips,
    -- exact values, in minutes, rounded for reading only
    round(percentile_cont(0.25) WITHIN GROUP (ORDER BY ride_length_min)::numeric, 2) AS p25_min,
    round(percentile_cont(0.50) WITHIN GROUP (ORDER BY ride_length_min)::numeric, 2) AS median_min,
    round(percentile_cont(0.75) WITHIN GROUP (ORDER BY ride_length_min)::numeric, 2) AS p75_min
FROM clean.trips
GROUP BY GROUPING SETS (
    (trip_year, member_casual),
    (trip_year, member_casual, is_weekend),
    (trip_year, member_casual, season)
);

-- ---------------------------------------------------------------------------
-- 3. Checks — any failure STOPS the file and nothing above is kept
-- ---------------------------------------------------------------------------
DO $$
DECLARE
    bad text;
BEGIN
    -- 3a. The summary keeps every clean trip: totals = clean.rule_log 'KEPT' row
    --     (built in Process, independently of this file).
    SELECT format('l1_trip_counts total %s / casual %s / member %s  vs  rule_log %s / %s / %s',
                  s.total, s.casual, s.member, r.rows, r.casual_rows, r.member_rows)
      INTO bad
      FROM (SELECT sum(trip_count) AS total,
                   sum(trip_count) FILTER (WHERE member_casual = 'casual') AS casual,
                   sum(trip_count) FILTER (WHERE member_casual = 'member') AS member
              FROM clean.l1_trip_counts) s
      CROSS JOIN (SELECT * FROM clean.rule_log WHERE step = 'KEPT (clean.trips)') r
     WHERE s.total IS DISTINCT FROM r.rows
        OR s.casual IS DISTINCT FROM r.casual_rows
        OR s.member IS DISTINCT FROM r.member_rows;
    IF bad IS NOT NULL THEN RAISE EXCEPTION 'Check 3a failed (trips lost or added): %', bad; END IF;

    -- 3b. No NULL in any grouping column (a NULL group would hide trips from every filter)
    SELECT count(*)::text INTO bad FROM clean.l1_trip_counts
     WHERE trip_year IS NULL OR trip_month IS NULL OR day_of_week IS NULL OR start_hour IS NULL
        OR member_casual IS NULL OR rideable_type IS NULL
        OR has_start_station IS NULL OR has_end_station IS NULL;
    IF bad <> '0' THEN RAISE EXCEPTION 'Check 3b failed: % summary rows have a NULL grouping value', bad; END IF;

    -- 3c. Ride-length table covers the same trips: 'all' = counts table; slices add up to 'all'
    SELECT string_agg(format('%s %s: all=%s counts=%s day_types=%s seasons=%s',
                             a.trip_year, a.member_casual, a.trips, c.trips, d.trips, s.trips), '; ')
      INTO bad
      FROM (SELECT trip_year, member_casual, trips FROM clean.l1_ride_length WHERE slice_type = 'all') a
      JOIN (SELECT trip_year, member_casual, sum(trip_count) AS trips
              FROM clean.l1_trip_counts GROUP BY 1, 2) c USING (trip_year, member_casual)
      JOIN (SELECT trip_year, member_casual, sum(trips) AS trips
              FROM clean.l1_ride_length WHERE slice_type = 'day_type' GROUP BY 1, 2) d USING (trip_year, member_casual)
      JOIN (SELECT trip_year, member_casual, sum(trips) AS trips
              FROM clean.l1_ride_length WHERE slice_type = 'season' GROUP BY 1, 2) s USING (trip_year, member_casual)
     WHERE a.trips <> c.trips OR a.trips <> d.trips OR a.trips <> s.trips;
    IF bad IS NOT NULL THEN RAISE EXCEPTION 'Check 3c failed (ride-length trips do not add up): %', bad; END IF;

    -- 3d. Each stored median really is a median, tested by a DIFFERENT method (counting, not
    --     sorting): at most half the trips are shorter, at least half are this long or shorter.
    --     Safe with the stored 2-decimal rounding: ride_length_min itself has 2 decimals, so
    --     rounding can only land on a neighbouring data value, never past one.
    SELECT string_agg(format('%s %s median %s: shorter=%s, at_or_below=%s, half=%s',
                             m.trip_year, m.member_casual, m.median_min,
                             t.shorter, t.at_or_below, m.trips / 2.0), '; ')
      INTO bad
      FROM clean.l1_ride_length m
      JOIN (SELECT c.trip_year, c.member_casual,
                   count(*) FILTER (WHERE c.ride_length_min <  r.median_min) AS shorter,
                   count(*) FILTER (WHERE c.ride_length_min <= r.median_min) AS at_or_below
              FROM clean.trips c
              JOIN clean.l1_ride_length r
                ON r.slice_type = 'all' AND r.trip_year = c.trip_year AND r.member_casual = c.member_casual
             GROUP BY 1, 2) t USING (trip_year, member_casual)
     WHERE m.slice_type = 'all'
       AND NOT (t.shorter <= m.trips / 2.0 AND t.at_or_below >= m.trips / 2.0);
    IF bad IS NOT NULL THEN RAISE EXCEPTION 'Check 3d failed (stored median is not a median): %', bad; END IF;
END $$;

-- ---------------------------------------------------------------------------
-- 4. Results — 2025 (hypothesis year). 2024 stays in the tables for the Level 2
--    stability table. Shares are % of that rider type's valid 2025 bike trips.
-- ---------------------------------------------------------------------------

-- M1. Trip volume by rider type
SELECT 'M1 trips' AS metric,
       member_casual,
       sum(trip_count)                                                   AS trips_2025,
       round(100.0 * sum(trip_count) / sum(sum(trip_count)) OVER (), 1)  AS pct_of_all_trips
FROM clean.l1_trip_counts
WHERE trip_year = 2025
GROUP BY member_casual
ORDER BY member_casual;

-- M2. Ride length (minutes): quartiles, casual beside member
SELECT 'M2 ride length' AS metric,
       slice_type, slice,
       max(median_min) FILTER (WHERE member_casual = 'casual') AS casual_median,
       max(median_min) FILTER (WHERE member_casual = 'member') AS member_median,
       max(p25_min)    FILTER (WHERE member_casual = 'casual') AS casual_p25,
       max(p75_min)    FILTER (WHERE member_casual = 'casual') AS casual_p75,
       max(p25_min)    FILTER (WHERE member_casual = 'member') AS member_p25,
       max(p75_min)    FILTER (WHERE member_casual = 'member') AS member_p75
FROM clean.l1_ride_length
WHERE trip_year = 2025
GROUP BY slice_type, slice
ORDER BY CASE slice_type WHEN 'all' THEN 1 WHEN 'day_type' THEN 2 ELSE 3 END,
         CASE slice WHEN 'Winter' THEN 1 WHEN 'Spring' THEN 2 WHEN 'Summer' THEN 3 WHEN 'Autumn' THEN 4 ELSE 0 END,
         slice;

-- M3. Day of week: share of each rider type's trips
SELECT 'M3 day of week' AS metric,
       day_of_week,
       (ARRAY['Sun','Mon','Tue','Wed','Thu','Fri','Sat'])[day_of_week] AS day,
       round(100.0 * sum(trip_count) FILTER (WHERE member_casual = 'casual')
             / sum(sum(trip_count) FILTER (WHERE member_casual = 'casual')) OVER (), 1) AS casual_pct,
       round(100.0 * sum(trip_count) FILTER (WHERE member_casual = 'member')
             / sum(sum(trip_count) FILTER (WHERE member_casual = 'member')) OVER (), 1) AS member_pct
FROM clean.l1_trip_counts
WHERE trip_year = 2025
GROUP BY day_of_week
ORDER BY day_of_week;

-- M4. Month: share of each rider type's trips (season from data_notes §5)
SELECT 'M4 month' AS metric,
       extract(month FROM trip_month)::int AS month,
       CASE WHEN extract(month FROM trip_month) IN (12, 1, 2) THEN 'Winter'
            WHEN extract(month FROM trip_month) IN (3, 4, 5)  THEN 'Spring'
            WHEN extract(month FROM trip_month) IN (6, 7, 8)  THEN 'Summer'
            ELSE 'Autumn' END AS season,
       round(100.0 * sum(trip_count) FILTER (WHERE member_casual = 'casual')
             / sum(sum(trip_count) FILTER (WHERE member_casual = 'casual')) OVER (), 1) AS casual_pct,
       round(100.0 * sum(trip_count) FILTER (WHERE member_casual = 'member')
             / sum(sum(trip_count) FILTER (WHERE member_casual = 'member')) OVER (), 1) AS member_pct
FROM clean.l1_trip_counts
WHERE trip_year = 2025
GROUP BY trip_month
ORDER BY trip_month;

-- M5. Start hour, weekday vs weekend: % of that group's trips (each column sums to 100)
--     Shows whether commute peaks exist before Level 2 defines the H1 window.
WITH g AS (
    SELECT start_hour,
           member_casual || CASE WHEN day_of_week IN (1, 7) THEN '_weekend' ELSE '_weekday' END AS grp,
           sum(trip_count) AS trips
    FROM clean.l1_trip_counts
    WHERE trip_year = 2025
    GROUP BY 1, 2
), p AS (
    SELECT start_hour, grp, 100.0 * trips / sum(trips) OVER (PARTITION BY grp) AS pct FROM g
)
SELECT 'M5 start hour' AS metric,
       start_hour,
       round(max(pct) FILTER (WHERE grp = 'casual_weekday'), 1) AS casual_weekday_pct,
       round(max(pct) FILTER (WHERE grp = 'member_weekday'), 1) AS member_weekday_pct,
       round(max(pct) FILTER (WHERE grp = 'casual_weekend'), 1) AS casual_weekend_pct,
       round(max(pct) FILTER (WHERE grp = 'member_weekend'), 1) AS member_weekend_pct
FROM p
GROUP BY start_hour
ORDER BY start_hour;

-- M6. Bike type and station coverage (coverage = how much of H2 can be measured)
SELECT 'M6 bike type + stations' AS metric,
       member_casual,
       rideable_type,
       sum(trip_count) AS trips,
       round(100.0 * sum(trip_count) / sum(sum(trip_count)) OVER (PARTITION BY member_casual), 1) AS pct_of_rider_type,
       round(100.0 * sum(trip_count) FILTER (WHERE has_start_station) / sum(trip_count), 1) AS pct_with_start_station,
       round(100.0 * sum(trip_count) FILTER (WHERE has_end_station)   / sum(trip_count), 1) AS pct_with_end_station,
       round(100.0 * sum(trip_count) FILTER (WHERE has_start_station AND has_end_station) / sum(trip_count), 1) AS pct_with_both
FROM clean.l1_trip_counts
WHERE trip_year = 2025
GROUP BY member_casual, rideable_type
ORDER BY member_casual, rideable_type;

-- H3. Verdict against the thresholds fixed before the data (project_charter §6).
--     Thresholds are typed here exactly as written in the charter; change them only with
--     a Decision Log row. Each part is judged separately; H3 is confirmed only if all pass.
WITH thresholds AS (
    SELECT 33.0 AS weekend_min_pct, 10.0 AS weekend_gap_pts,
           30.0 AS summer_min_pct,  10.0 AS summer_gap_pts,
            5.0 AS median_gap_min
), shares AS (
    SELECT member_casual,
           100.0 * sum(trip_count) FILTER (WHERE day_of_week IN (1, 7)) / sum(trip_count) AS weekend_pct,
           100.0 * sum(trip_count) FILTER (WHERE extract(month FROM trip_month) IN (6, 7, 8))
                 / sum(trip_count)                                                      AS summer_pct
    FROM clean.l1_trip_counts
    WHERE trip_year = 2025
    GROUP BY member_casual
), v AS (
    SELECT c.weekend_pct AS c_wk, m.weekend_pct AS m_wk,
           c.summer_pct  AS c_su, m.summer_pct  AS m_su,
           (SELECT median_min FROM clean.l1_ride_length
             WHERE trip_year = 2025 AND slice_type = 'all' AND member_casual = 'casual') AS c_med,
           (SELECT median_min FROM clean.l1_ride_length
             WHERE trip_year = 2025 AND slice_type = 'all' AND member_casual = 'member') AS m_med
    FROM shares c, shares m
    WHERE c.member_casual = 'casual' AND m.member_casual = 'member'
)
SELECT 'H3 verdict' AS metric, part, casual, member, gap, rule,
       CASE WHEN passed THEN 'PASS' ELSE 'FAIL' END AS result
FROM (
    SELECT 1 AS n, 'Weekend share (%)' AS part,
           round(c_wk, 1) AS casual, round(m_wk, 1) AS member, round(c_wk - m_wk, 1) AS gap,
           format('casual >= %s%% and gap >= %s pts', weekend_min_pct, weekend_gap_pts) AS rule,
           (c_wk >= weekend_min_pct AND c_wk - m_wk >= weekend_gap_pts) AS passed
    FROM v, thresholds
    UNION ALL
    SELECT 2, 'Jun-Aug share (%)',
           round(c_su, 1), round(m_su, 1), round(c_su - m_su, 1),
           format('casual >= %s%% and gap >= %s pts', summer_min_pct, summer_gap_pts),
           (c_su >= summer_min_pct AND c_su - m_su >= summer_gap_pts)
    FROM v, thresholds
    UNION ALL
    SELECT 3, 'Median ride length (min)',
           c_med, m_med, c_med - m_med,
           format('casual median >= member + %s min', median_gap_min),
           (c_med - m_med >= median_gap_min)
    FROM v, thresholds
) x
ORDER BY n;
