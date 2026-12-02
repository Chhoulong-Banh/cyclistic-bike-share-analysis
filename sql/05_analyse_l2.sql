-- database: DB_NAME
/*
 05_analyse_l2.sql — Level 2: which casual trips already look like member trips, and how many?
                     Builds station, corridor and segment summary tables, checks them, prints
                     the H1 and H2 verdicts, segment sizes S1–S4, the unique total, the station
                     and corridor lists, and the 2024-vs-2025 stability table (same style as
                     sql/04_analyse_l1.sql).

 Phase:        Analyse (Level 2)
 Run:          python scripts/run_sql.py sql/05_analyse_l2.sql --allow-write
 Run order:    after sql/04_analyse_l1.sql (uses clean.l1_trip_counts and clean.l1_ride_length)
 Requires:     clean.trips, clean.rule_log (scripts/03_clean.py); the two l1_ tables (SETUP step 10)
 Re-run safe:  yes — drops and rebuilds the three l2_ tables only, in ONE transaction:
               if any check fails, nothing is kept and the previous tables stay as they were.
 Reads:        clean.trips, clean.rule_log, clean.l1_trip_counts, clean.l1_ride_length (never changed)
 Side effects: replaces the three l2_ tables below; nothing else is changed
 Writes:       clean.l2_station_stats  — per year × station: trips touching it (either end) by rider
                                         type, rank, member share, in_h2_set
               clean.l2_corridor_stats — per year × station pair (both directions): trips by rider
                                         type, member share, is_member_corridor
               clean.l2_segment_counts — per year × rider type × segment flags: trip counts
 Expected:     every check passes; then result tables L2-1 … L2-8
 Time:         roughly 10–20 min on Azure B1ms (Level 1 took ~5–10 min; this reads clean.trips
               about five times, Level 1 about three)
 Result recorded in: docs/analysis_results.md §2–§3, on 2026-12-02

 Definitions — all fixed in docs/MASTER_PLAN.md Decision Log on 2026-12-02, BEFORE this file was run
 - Weekday            = day_of_week 2–6 (Mon–Fri; 1 = Sunday). Weekdays include public holidays.
 - S1 When (H1)       = weekday trip starting in hours 7–9 or 16–18 (07:00–09:59, 16:00–18:59).
   Sensitivity        = literal window, hours 7–8 or 16–17 (reported beside S1, never instead of it).
 - H2 station set     = per year: the 50 stations with most trips touching them (either end, all clean
                        trips; ties by station name), of which member share ≥ 70%.
 - S2 Where (H2)      = trip that starts OR ends at a station in that year's H2 set.
 - Corridor           = station pair, both directions combined; trips with both stations recorded and
                        start ≠ end; member corridor = ≥ 1,000 trips that year AND member share ≥ 70%.
 - S3 Route           = trip on a member corridor of that year.
 - S4 Where + when    = S1 AND (S2 OR S3).  Unique total = S1 OR S2 OR S3 (each trip counted once).
 - Shares             = % of that year's valid casual bike trips (trips, never riders). Station-based
                        shares are also shown among trips that have a station, with the coverage.
 - 2024 stability     = the same RULES applied to 2024's own data (not 2025's station list).
 - Held / shifted     = held if the verdict (PASS/FAIL) is the same in both years, else shifted.
 Station names are the canonical names from clean.trips (ref.station_map); hour, day and year come
 from started_at (Chicago local time).
*/

-- Database guard: stop here unless this database holds the tables this file needs.
DO $$
BEGIN
    IF to_regclass('clean.trips') IS NULL OR to_regclass('clean.rule_log') IS NULL
       OR to_regclass('clean.l1_trip_counts') IS NULL OR to_regclass('clean.l1_ride_length') IS NULL THEN
        RAISE EXCEPTION 'Missing tables in database "%" — need clean.trips, clean.rule_log and the l1_ tables. Run sql/04_analyse_l1.sql first, in your project database (DB_NAME in private/.env).',
            current_database();
    END IF;
END $$;

-- ---------------------------------------------------------------------------
-- 1. Build: clean.l2_station_stats (trips touching each station, either end)
--    A trip counts once per station it touches: a trip that starts and ends at the same
--    station counts once for that station, not twice.
-- ---------------------------------------------------------------------------
DROP TABLE IF EXISTS clean.l2_station_stats;

CREATE TABLE clean.l2_station_stats AS
WITH ends AS (
    SELECT trip_year, member_casual, start_station_canonical AS station
    FROM clean.trips
    WHERE has_start_station
    UNION ALL
    SELECT trip_year, member_casual, end_station_canonical
    FROM clean.trips
    WHERE has_end_station
      AND NOT (has_start_station AND end_station_canonical = start_station_canonical)
), per_station AS (
    SELECT trip_year,
           station,
           count(*)                                          AS trips_all,
           count(*) FILTER (WHERE member_casual = 'casual')  AS trips_casual,
           count(*) FILTER (WHERE member_casual = 'member')  AS trips_member
    FROM ends
    GROUP BY trip_year, station
)
SELECT
    trip_year,
    station,
    trips_all,
    trips_casual,
    trips_member,
    trips_member::numeric / trips_all                                             AS member_share,  -- full precision; rounded only when shown
    row_number() OVER (PARTITION BY trip_year ORDER BY trips_all DESC, station)  AS volume_rank,
    (row_number() OVER (PARTITION BY trip_year ORDER BY trips_all DESC, station) <= 50
     AND trips_member::numeric / trips_all >= 0.70)                               AS in_h2_set
FROM per_station;

-- ---------------------------------------------------------------------------
-- 2. Build: clean.l2_corridor_stats (station pairs, both directions combined)
-- ---------------------------------------------------------------------------
DROP TABLE IF EXISTS clean.l2_corridor_stats;

CREATE TABLE clean.l2_corridor_stats AS
WITH pairs AS (
    SELECT trip_year,
           member_casual,
           least(start_station_canonical, end_station_canonical)    AS station_a,
           greatest(start_station_canonical, end_station_canonical) AS station_b
    FROM clean.trips
    WHERE has_start_station AND has_end_station
      AND start_station_canonical <> end_station_canonical      -- round trips excluded
)
SELECT
    trip_year,
    station_a,
    station_b,
    count(*)                                                     AS trips_all,
    count(*) FILTER (WHERE member_casual = 'casual')             AS trips_casual,
    count(*) FILTER (WHERE member_casual = 'member')             AS trips_member,
    (count(*) FILTER (WHERE member_casual = 'member'))::numeric / count(*)          AS member_share,  -- full precision
    (count(*) >= 1000
     AND (count(*) FILTER (WHERE member_casual = 'member'))::numeric / count(*) >= 0.70) AS is_member_corridor
FROM pairs
GROUP BY trip_year, station_a, station_b;

-- ---------------------------------------------------------------------------
-- 3. Build: clean.l2_segment_counts (every clean trip, flagged, then counted)
--    One row per year × rider type × combination of flags. Overlaps and the unique total
--    come from adding the right rows — no trip is ever counted twice.
-- ---------------------------------------------------------------------------
DROP TABLE IF EXISTS clean.l2_segment_counts;

CREATE TABLE clean.l2_segment_counts AS
WITH h2 AS (
    SELECT trip_year, station FROM clean.l2_station_stats WHERE in_h2_set
), corr AS (
    SELECT trip_year, station_a, station_b FROM clean.l2_corridor_stats WHERE is_member_corridor
), flagged AS (
    SELECT
        t.trip_year,
        t.member_casual,
        -- when
        (t.day_of_week BETWEEN 2 AND 6 AND t.start_hour IN (7, 8, 9, 16, 17, 18)) AS in_s1,
        (t.day_of_week BETWEEN 2 AND 6 AND t.start_hour IN (7, 8, 16, 17))       AS in_s1_literal,
        -- where (station)
        (hs.station IS NOT NULL OR he.station IS NOT NULL)                         AS in_s2,
        -- route (corridor)
        (c.station_a IS NOT NULL)                                                  AS in_s3,
        -- coverage: can this trip be judged on stations / corridors at all?
        (t.has_start_station OR t.has_end_station)                                 AS has_a_station,
        (t.has_start_station AND t.has_end_station
         AND t.start_station_canonical <> t.end_station_canonical)                 AS corridor_eligible
    FROM clean.trips t
    LEFT JOIN h2 hs ON t.has_start_station AND hs.trip_year = t.trip_year
                   AND hs.station = t.start_station_canonical
    LEFT JOIN h2 he ON t.has_end_station   AND he.trip_year = t.trip_year
                   AND he.station = t.end_station_canonical
    LEFT JOIN corr c ON t.has_start_station AND t.has_end_station
                    AND c.trip_year = t.trip_year
                    AND c.station_a = least(t.start_station_canonical, t.end_station_canonical)
                    AND c.station_b = greatest(t.start_station_canonical, t.end_station_canonical)
)
SELECT trip_year, member_casual, in_s1, in_s1_literal, in_s2, in_s3, has_a_station, corridor_eligible,
       count(*)::bigint AS trip_count
FROM flagged
GROUP BY 1, 2, 3, 4, 5, 6, 7, 8;

-- ---------------------------------------------------------------------------
-- 4. Checks — any failure STOPS the file and nothing above is kept.
--    Every check compares against something built separately, and fails if rows are missing.
-- ---------------------------------------------------------------------------
DO $$
DECLARE
    bad text;
BEGIN
    -- 4a. Segment table keeps every clean trip: totals = clean.rule_log 'KEPT' row (exactly one).
    IF (SELECT count(*) FROM clean.rule_log WHERE step = 'KEPT (clean.trips)') <> 1 THEN
        RAISE EXCEPTION 'Check 4a cannot run: clean.rule_log needs exactly one ''KEPT (clean.trips)'' row — re-run scripts/03_clean.py';
    END IF;
    SELECT format('l2_segment_counts %s / casual %s / member %s  vs  rule_log %s / %s / %s',
                  s.total, s.casual, s.member, r.rows, r.casual_rows, r.member_rows)
      INTO bad
      FROM (SELECT sum(trip_count) AS total,
                   sum(trip_count) FILTER (WHERE member_casual = 'casual') AS casual,
                   sum(trip_count) FILTER (WHERE member_casual = 'member') AS member
              FROM clean.l2_segment_counts) s
      CROSS JOIN (SELECT * FROM clean.rule_log WHERE step = 'KEPT (clean.trips)') r
     WHERE s.total IS DISTINCT FROM r.rows
        OR s.casual IS DISTINCT FROM r.casual_rows
        OR s.member IS DISTINCT FROM r.member_rows;
    IF bad IS NOT NULL THEN RAISE EXCEPTION 'Check 4a failed (trips lost or added): %', bad; END IF;

    -- 4b. No NULL flag (a NULL would drop trips out of every segment silently).
    SELECT count(*)::text INTO bad FROM clean.l2_segment_counts
     WHERE trip_year IS NULL OR member_casual IS NULL OR in_s1 IS NULL OR in_s1_literal IS NULL
        OR in_s2 IS NULL OR in_s3 IS NULL OR has_a_station IS NULL OR corridor_eligible IS NULL;
    IF bad <> '0' THEN RAISE EXCEPTION 'Check 4b failed: % segment rows have a NULL flag', bad; END IF;

    -- 4c. S1 agrees with Level 1, built separately: weekday trips in hours 7–9 / 16–18 counted
    --     from clean.l1_trip_counts must equal S1 here, per year × rider type (FULL JOIN: a
    --     missing group fails instead of dropping out).
    WITH a AS (SELECT trip_year, member_casual, sum(trip_count) AS n FROM clean.l2_segment_counts
                WHERE in_s1 GROUP BY 1, 2),
         b AS (SELECT trip_year, member_casual, sum(trip_count) AS n FROM clean.l1_trip_counts
                WHERE day_of_week BETWEEN 2 AND 6 AND start_hour IN (7, 8, 9, 16, 17, 18) GROUP BY 1, 2)
    SELECT string_agg(format('%s %s: l2=%s l1=%s', trip_year, member_casual, a.n, b.n), '; ')
      INTO bad
      FROM a FULL JOIN b USING (trip_year, member_casual)
     WHERE a.n IS DISTINCT FROM b.n;
    IF bad IS NOT NULL THEN RAISE EXCEPTION 'Check 4c failed (S1 disagrees with Level 1): %', bad; END IF;

    -- 4d. Station table adds up: per year, Σ station trips = trips with a start station +
    --     trips with a different end station, counted straight from clean.trips.
    WITH a AS (SELECT trip_year, sum(trips_all) AS n FROM clean.l2_station_stats GROUP BY 1),
         b AS (SELECT trip_year,
                      count(*) FILTER (WHERE has_start_station)
                    + count(*) FILTER (WHERE has_end_station
                                       AND NOT (has_start_station AND end_station_canonical = start_station_canonical)) AS n
                 FROM clean.trips GROUP BY 1)
    SELECT string_agg(format('%s: stations=%s trips=%s', trip_year, a.n, b.n), '; ')
      INTO bad
      FROM a FULL JOIN b USING (trip_year)
     WHERE a.n IS DISTINCT FROM b.n;
    IF bad IS NOT NULL THEN RAISE EXCEPTION 'Check 4d failed (station counts do not add up): %', bad; END IF;

    -- 4e. Exactly 50 stations ranked ≤ 50 in every year (the "50 busiest" is exact).
    WITH y AS (SELECT DISTINCT trip_year FROM clean.l1_trip_counts),
         r AS (SELECT trip_year, count(*) AS n FROM clean.l2_station_stats WHERE volume_rank <= 50 GROUP BY 1)
    SELECT string_agg(format('%s: %s', trip_year, coalesce(r.n, 0)), '; ')
      INTO bad
      FROM y LEFT JOIN r USING (trip_year)
     WHERE coalesce(r.n, 0) <> 50;
    IF bad IS NOT NULL THEN RAISE EXCEPTION 'Check 4e failed (not exactly 50 ranked stations): %', bad; END IF;

    -- 4f. Corridor table adds up: per year, Σ corridor trips = corridor-eligible trips in the
    --     segment table (two different builds of the same population).
    WITH a AS (SELECT trip_year, sum(trips_all) AS n FROM clean.l2_corridor_stats GROUP BY 1),
         b AS (SELECT trip_year, sum(trip_count) AS n FROM clean.l2_segment_counts
                WHERE corridor_eligible GROUP BY 1)
    SELECT string_agg(format('%s: corridors=%s eligible=%s', trip_year, a.n, b.n), '; ')
      INTO bad
      FROM a FULL JOIN b USING (trip_year)
     WHERE a.n IS DISTINCT FROM b.n;
    IF bad IS NOT NULL THEN RAISE EXCEPTION 'Check 4f failed (corridor counts do not add up): %', bad; END IF;

    -- 4g. Flags are consistent: S3 only on corridor-eligible trips; S2 only on trips with a station;
    --     the literal window is inside the wider one.
    SELECT count(*)::text INTO bad FROM clean.l2_segment_counts
     WHERE (in_s3 AND NOT corridor_eligible) OR (in_s2 AND NOT has_a_station)
        OR (in_s1_literal AND NOT in_s1);
    IF bad <> '0' THEN RAISE EXCEPTION 'Check 4g failed: % segment rows have impossible flag combinations', bad; END IF;
END $$;

-- ---------------------------------------------------------------------------
-- 5. Results. Shares are % of that year's valid casual bike trips unless the column says otherwise.
-- ---------------------------------------------------------------------------

-- L2-1. H1 verdict (2025): weekday commute-hour trips ≥ 20% of casual trips
WITH t AS (
    SELECT member_casual,
           sum(trip_count)                                    AS trips,
           sum(trip_count) FILTER (WHERE in_s1)               AS s1,
           sum(trip_count) FILTER (WHERE in_s1_literal)       AS s1_literal
    FROM clean.l2_segment_counts WHERE trip_year = 2025 GROUP BY 1
)
SELECT 'L2-1 H1 verdict' AS metric,
       window_used,
       round(100.0 * c.n / c.trips, 1) AS casual_pct,
       round(100.0 * m.n / m.trips, 1) AS member_pct,
       'casual >= 20.0%'               AS rule,
       CASE WHEN 100.0 * c.n / c.trips >= 20 THEN 'PASS' ELSE 'FAIL' END AS result
FROM (SELECT 'Decided: hours 7-9, 16-18' AS window_used, 1 AS k, s1 AS n, trips FROM t WHERE member_casual = 'casual'
      UNION ALL
      SELECT 'Sensitivity: hours 7-8, 16-17', 2, s1_literal, trips FROM t WHERE member_casual = 'casual') c
JOIN (SELECT 1 AS k, s1 AS n, trips FROM t WHERE member_casual = 'member'
      UNION ALL
      SELECT 2, s1_literal, trips FROM t WHERE member_casual = 'member') m USING (k)
ORDER BY k;

-- L2-2. H2 verdict (2025): casual trips starting or ending at the H2 station set ≥ 15%
WITH t AS (
    SELECT sum(trip_count)                               AS trips,
           sum(trip_count) FILTER (WHERE has_a_station)  AS with_station,
           sum(trip_count) FILTER (WHERE in_s2)          AS s2
    FROM clean.l2_segment_counts WHERE trip_year = 2025 AND member_casual = 'casual'
)
SELECT 'L2-2 H2 verdict' AS metric,
       (SELECT count(*) FROM clean.l2_station_stats WHERE trip_year = 2025 AND in_h2_set) AS stations_in_set,
       round(100.0 * s2 / trips, 1)           AS casual_pct_of_all,
       round(100.0 * s2 / with_station, 1)    AS casual_pct_of_trips_with_station,
       round(100.0 * with_station / trips, 1) AS station_coverage_pct,
       'casual_pct_of_all >= 15.0%'           AS rule,
       CASE WHEN 100.0 * s2 / trips >= 15 THEN 'PASS' ELSE 'FAIL' END AS result
FROM t;

-- L2-3. The H2 station set (2025): busiest 50 with member share ≥ 70%, by volume rank
SELECT 'L2-3 H2 stations' AS metric,
       volume_rank, station, trips_all, trips_casual,
       round(100.0 * trips_member / trips_all, 1) AS member_share_pct
FROM clean.l2_station_stats
WHERE trip_year = 2025 AND in_h2_set
ORDER BY volume_rank;

-- L2-4. Member corridors (2025): how many, and the 20 with most casual trips
SELECT 'L2-4 corridors' AS metric,
       (SELECT count(*) FROM clean.l2_corridor_stats WHERE trip_year = 2025 AND is_member_corridor) AS member_corridors,
       station_a, station_b, trips_all, trips_casual,
       round(100.0 * trips_member / trips_all, 1) AS member_share_pct
FROM clean.l2_corridor_stats
WHERE trip_year = 2025 AND is_member_corridor
ORDER BY trips_casual DESC, station_a, station_b
LIMIT 20;

-- L2-5. Segment sizes (2025): casual vs member, % of each rider type's trips
WITH c AS (
    SELECT member_casual, sum(trip_count) AS trips,
           sum(trip_count) FILTER (WHERE in_s1)                          AS s1,
           sum(trip_count) FILTER (WHERE in_s2)                          AS s2,
           sum(trip_count) FILTER (WHERE in_s3)                          AS s3,
           sum(trip_count) FILTER (WHERE in_s1 AND (in_s2 OR in_s3))     AS s4,
           sum(trip_count) FILTER (WHERE in_s1 OR in_s2 OR in_s3)        AS any_seg,
           sum(trip_count) FILTER (WHERE in_s1 AND in_s2)                AS s1_s2,
           sum(trip_count) FILTER (WHERE in_s1 AND in_s3)                AS s1_s3,
           sum(trip_count) FILTER (WHERE in_s2 AND in_s3)                AS s2_s3
    FROM clean.l2_segment_counts WHERE trip_year = 2025 GROUP BY 1
), long AS (
    SELECT member_casual, trips, seg, ord, n
    FROM c, LATERAL (VALUES
        (1, 'S1 When: weekday 7-9 / 16-18', s1),
        (2, 'S2 Where: H2 station set', s2),
        (3, 'S3 Route: member corridor', s3),
        (4, 'S4 Where + when: S1 and (S2 or S3)', s4),
        (5, 'Unique total: S1 or S2 or S3', any_seg),
        (6, 'Overlap S1 and S2', s1_s2),
        (7, 'Overlap S1 and S3', s1_s3),
        (8, 'Overlap S2 and S3', s2_s3)) v(ord, seg, n)
)
SELECT 'L2-5 segments' AS metric, seg AS segment,
       max(n) FILTER (WHERE member_casual = 'casual')                                   AS casual_trips,
       round(100.0 * max(n) FILTER (WHERE member_casual = 'casual')
                   / max(trips) FILTER (WHERE member_casual = 'casual'), 1)            AS casual_pct,
       round(100.0 * max(n) FILTER (WHERE member_casual = 'member')
                   / max(trips) FILTER (WHERE member_casual = 'member'), 1)            AS member_pct
FROM long
GROUP BY ord, seg
ORDER BY ord;

-- L2-6. Coverage (2025, casual): how many trips can be judged on stations / corridors at all
SELECT 'L2-6 coverage' AS metric,
       sum(trip_count)                                                                AS casual_trips,
       round(100.0 * sum(trip_count) FILTER (WHERE has_a_station) / sum(trip_count), 1)     AS pct_with_a_station,
       round(100.0 * sum(trip_count) FILTER (WHERE corridor_eligible) / sum(trip_count), 1) AS pct_corridor_eligible
FROM clean.l2_segment_counts
WHERE trip_year = 2025 AND member_casual = 'casual';

-- L2-7. Stability: H1–H3 for 2024 beside 2025, same rules on each year's own data
WITH seg AS (
    SELECT trip_year,
           100.0 * sum(trip_count) FILTER (WHERE in_s1)         / sum(trip_count) AS h1,
           100.0 * sum(trip_count) FILTER (WHERE in_s1_literal) / sum(trip_count) AS h1_literal,
           100.0 * sum(trip_count) FILTER (WHERE in_s2)         / sum(trip_count) AS h2
    FROM clean.l2_segment_counts WHERE member_casual = 'casual' GROUP BY 1
), l1 AS (
    SELECT trip_year, member_casual,
           100.0 * sum(trip_count) FILTER (WHERE day_of_week IN (1, 7)) / sum(trip_count)                  AS wk,
           100.0 * sum(trip_count) FILTER (WHERE extract(month FROM trip_month) IN (6, 7, 8)) / sum(trip_count) AS su
    FROM clean.l1_trip_counts GROUP BY 1, 2
), med AS (
    SELECT trip_year,
           max(median_min) FILTER (WHERE member_casual = 'casual')
         - max(median_min) FILTER (WHERE member_casual = 'member') AS gap
    FROM clean.l1_ride_length WHERE slice_type = 'all' GROUP BY 1
), v AS (
    SELECT s.trip_year,
           s.h1, s.h1_literal, s.h2,
           c.wk AS wk_c, c.wk - m.wk AS wk_gap,
           c.su AS su_c, c.su - m.su AS su_gap,
           d.gap
    FROM seg s
    JOIN l1 c ON c.trip_year = s.trip_year AND c.member_casual = 'casual'
    JOIN l1 m ON m.trip_year = s.trip_year AND m.member_casual = 'member'
    JOIN med d ON d.trip_year = s.trip_year
), rows AS (
    SELECT trip_year, ord, measure, value,
           CASE WHEN pass THEN 'PASS' ELSE 'FAIL' END AS verdict
    FROM v, LATERAL (VALUES
        (1, 'H1 casual % in hours 7-9/16-18 (>= 20)',            round(h1, 1),         h1 >= 20),
        (2, 'H1 sensitivity, hours 7-8/16-17 (>= 20)',           round(h1_literal, 1), h1_literal >= 20),
        (3, 'H2 casual % at H2 station set (>= 15)',             round(h2, 1),         h2 >= 15),
        (4, 'H3 weekend: casual % (>= 33, gap >= 10)',           round(wk_c, 1),       wk_c >= 33 AND wk_gap >= 10),
        (5, 'H3 Jun-Aug: casual % (>= 30, gap >= 10)',           round(su_c, 1),       su_c >= 30 AND su_gap >= 10),
        (6, 'H3 median gap, minutes (>= 5)',                     round(gap, 2),        gap >= 5)
    ) x(ord, measure, value, pass)
)
SELECT 'L2-7 stability' AS metric, measure,
       max(value)   FILTER (WHERE trip_year = 2024) AS value_2024,
       max(verdict) FILTER (WHERE trip_year = 2024) AS verdict_2024,
       max(value)   FILTER (WHERE trip_year = 2025) AS value_2025,
       max(verdict) FILTER (WHERE trip_year = 2025) AS verdict_2025,
       CASE WHEN max(verdict) FILTER (WHERE trip_year = 2024)
               = max(verdict) FILTER (WHERE trip_year = 2025) THEN 'held' ELSE 'shifted' END AS status
FROM rows
GROUP BY ord, measure
ORDER BY ord;

-- L2-8. How much the H2 station set changed between years (context for the stability table)
SELECT 'L2-8 station set overlap' AS metric,
       (SELECT count(*) FROM clean.l2_station_stats WHERE trip_year = 2024 AND in_h2_set) AS set_2024,
       (SELECT count(*) FROM clean.l2_station_stats WHERE trip_year = 2025 AND in_h2_set) AS set_2025,
       (SELECT count(*) FROM clean.l2_station_stats a
          JOIN clean.l2_station_stats b USING (station)
         WHERE a.trip_year = 2024 AND a.in_h2_set AND b.trip_year = 2025 AND b.in_h2_set) AS in_both;
