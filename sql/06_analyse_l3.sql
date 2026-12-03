-- database: DB_NAME
/*
 06_analyse_l3.sql — Level 3: split casual trips into non-overlapping pieces and measure how
                     touristy each piece is (the inputs for criterion v2).

 Phase:        Analyse (Level 3)
 Run:          python scripts/run_sql.py sql/06_analyse_l3.sql --allow-write
 Run order:    after sql/05_analyse_l2.sql (uses clean.l2_station_stats, clean.l2_corridor_stats,
               clean.l2_segment_counts)
 Re-run safe:  yes — drops and rebuilds the two l3_ tables only, in ONE transaction:
               if any check fails, nothing is kept.
 Reads:        clean.trips, clean.l2_station_stats, clean.l2_corridor_stats, clean.l2_segment_counts
 Writes:       clean.l3_tourist_stations — per year: the 10 stations with most casual trips touching
                                           them (either end; ties by station name)
               clean.l3_piece_counts     — per year × rider type × piece × touches_tourist ×
                                           has_a_station: trip counts
 Expected:     every check passes; then result tables L3-1 … L3-3
 Time:         roughly 3–6 min on Azure B1ms (reads clean.trips once)
 Result recorded in: docs/analysis_results.md §4, on 2026-12-04 (run 2026-12-03)

 Definitions — fixed in docs/MASTER_PLAN.md Decision Log on 2026-12-03, BEFORE this file was run
 - S1, S2, S3      = exactly as sql/05_analyse_l2.sql (same expressions, same l2_ tables).
 - Pieces (each trip in exactly one, checked in this order):
     Core          = S1 AND (S2 OR S3)          (= S4)
     Station-only  = S2, not S1
     Route-only    = S3, not S1, not S2
     Time-only     = S1, not S2, not S3
     None          = not in any segment (kept so the casual average uses the same measure)
 - Tourist station = one of that year's top-10 stations by casual trips touching it (either end).
 - touches_tourist = trip starts OR ends at a tourist station of its own year.
*/

-- Database guard
DO $$
BEGIN
    IF to_regclass('clean.trips') IS NULL OR to_regclass('clean.l2_station_stats') IS NULL
       OR to_regclass('clean.l2_corridor_stats') IS NULL OR to_regclass('clean.l2_segment_counts') IS NULL THEN
        RAISE EXCEPTION 'Missing tables in database "%" — run sql/05_analyse_l2.sql first, in your project database.',
            current_database();
    END IF;
END $$;

-- ---------------------------------------------------------------------------
-- 1. Build: clean.l3_tourist_stations (top-10 casual stations per year)
-- ---------------------------------------------------------------------------
DROP TABLE IF EXISTS clean.l3_tourist_stations;

CREATE TABLE clean.l3_tourist_stations AS
SELECT trip_year, station, trips_casual, casual_rank
FROM (
    SELECT trip_year, station, trips_casual,
           row_number() OVER (PARTITION BY trip_year ORDER BY trips_casual DESC, station) AS casual_rank
    FROM clean.l2_station_stats
) ranked
WHERE casual_rank <= 10;

-- ---------------------------------------------------------------------------
-- 2. Build: clean.l3_piece_counts (every clean trip, in exactly one piece)
-- ---------------------------------------------------------------------------
DROP TABLE IF EXISTS clean.l3_piece_counts;

CREATE TABLE clean.l3_piece_counts AS
WITH h2 AS (
    SELECT trip_year, station FROM clean.l2_station_stats WHERE in_h2_set
), corr AS (
    SELECT trip_year, station_a, station_b FROM clean.l2_corridor_stats WHERE is_member_corridor
), flagged AS (
    SELECT
        t.trip_year,
        t.member_casual,
        -- same three expressions as sql/05_analyse_l2.sql section 3
        (t.day_of_week BETWEEN 2 AND 6 AND t.start_hour IN (7, 8, 9, 16, 17, 18)) AS in_s1,
        (hs.station IS NOT NULL OR he.station IS NOT NULL)                         AS in_s2,
        (c.station_a IS NOT NULL)                                                  AS in_s3,
        (ts.station IS NOT NULL OR te.station IS NOT NULL)                         AS touches_tourist,
        (t.has_start_station OR t.has_end_station)                                 AS has_a_station
    FROM clean.trips t
    LEFT JOIN h2 hs ON t.has_start_station AND hs.trip_year = t.trip_year
                   AND hs.station = t.start_station_canonical
    LEFT JOIN h2 he ON t.has_end_station   AND he.trip_year = t.trip_year
                   AND he.station = t.end_station_canonical
    LEFT JOIN corr c ON t.has_start_station AND t.has_end_station
                    AND c.trip_year = t.trip_year
                    AND c.station_a = least(t.start_station_canonical, t.end_station_canonical)
                    AND c.station_b = greatest(t.start_station_canonical, t.end_station_canonical)
    LEFT JOIN clean.l3_tourist_stations ts ON t.has_start_station AND ts.trip_year = t.trip_year
                   AND ts.station = t.start_station_canonical
    LEFT JOIN clean.l3_tourist_stations te ON t.has_end_station   AND te.trip_year = t.trip_year
                   AND te.station = t.end_station_canonical
)
SELECT trip_year, member_casual,
       CASE WHEN in_s1 AND (in_s2 OR in_s3) THEN 'Core'
            WHEN in_s2                      THEN 'Station-only'
            WHEN in_s3                      THEN 'Route-only'
            WHEN in_s1                      THEN 'Time-only'
            ELSE 'None' END                 AS piece,
       touches_tourist, has_a_station,
       count(*)::bigint AS trip_count
FROM flagged
GROUP BY 1, 2, 3, 4, 5;

-- ---------------------------------------------------------------------------
-- 3. Checks — any failure STOPS the file and nothing above is kept.
--    Each compares against clean.l2_segment_counts, which was built separately in 05.
-- ---------------------------------------------------------------------------

-- 3a. Exactly 10 tourist stations in each of the two years (fails if a year is missing).
DO $$
DECLARE bad int;
BEGIN
    SELECT count(*) INTO bad FROM (
        SELECT y, (SELECT count(*) FROM clean.l3_tourist_stations s WHERE s.trip_year = y) AS n
        FROM unnest(ARRAY[2024, 2025]) AS y) x
    WHERE n <> 10;
    IF bad > 0 THEN RAISE EXCEPTION '3a FAILED: a year does not have exactly 10 tourist stations'; END IF;
END $$;

-- 3b. No NULLs.
DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM clean.l3_piece_counts
               WHERE trip_year IS NULL OR member_casual IS NULL OR piece IS NULL
                  OR touches_tourist IS NULL OR has_a_station IS NULL OR trip_count IS NULL) THEN
        RAISE EXCEPTION '3b FAILED: NULLs in clean.l3_piece_counts';
    END IF;
END $$;

-- 3c. Pieces match Level 2 exactly, for every year × rider type (4 groups must exist):
--     total = all trips · Core = S4 · Time-only = S1 − S4 · Station-only = S2 not S1 ·
--     Route-only = S3 not S1 not S2 · pieces except None = unique total.
DO $$
DECLARE groups int; bad int;
BEGIN
    WITH l2 AS (
        SELECT trip_year, member_casual,
               sum(trip_count)                                                     AS total,
               sum(trip_count) FILTER (WHERE in_s1 AND (in_s2 OR in_s3))           AS core,
               sum(trip_count) FILTER (WHERE in_s2 AND NOT in_s1)                  AS station_only,
               sum(trip_count) FILTER (WHERE in_s3 AND NOT in_s1 AND NOT in_s2)    AS route_only,
               sum(trip_count) FILTER (WHERE in_s1)
                 - sum(trip_count) FILTER (WHERE in_s1 AND (in_s2 OR in_s3))       AS time_only,
               sum(trip_count) FILTER (WHERE in_s1 OR in_s2 OR in_s3)              AS any_seg
        FROM clean.l2_segment_counts GROUP BY 1, 2
    ), l3 AS (
        SELECT trip_year, member_casual,
               sum(trip_count)                                          AS total,
               sum(trip_count) FILTER (WHERE piece = 'Core')            AS core,
               sum(trip_count) FILTER (WHERE piece = 'Station-only')    AS station_only,
               sum(trip_count) FILTER (WHERE piece = 'Route-only')      AS route_only,
               sum(trip_count) FILTER (WHERE piece = 'Time-only')       AS time_only,
               sum(trip_count) FILTER (WHERE piece <> 'None')           AS any_seg
        FROM clean.l3_piece_counts GROUP BY 1, 2
    )
    SELECT count(*), count(*) FILTER (WHERE
             l2.total IS DISTINCT FROM l3.total OR l2.core IS DISTINCT FROM l3.core
          OR l2.station_only IS DISTINCT FROM l3.station_only
          OR l2.route_only IS DISTINCT FROM l3.route_only
          OR l2.time_only IS DISTINCT FROM l3.time_only OR l2.any_seg IS DISTINCT FROM l3.any_seg)
      INTO groups, bad
    FROM l2 FULL JOIN l3 USING (trip_year, member_casual);
    IF groups <> 4 THEN RAISE EXCEPTION '3c FAILED: expected 4 year × rider groups, found %', groups; END IF;
    IF bad > 0 THEN RAISE EXCEPTION '3c FAILED: % group(s) where Level 3 pieces do not match Level 2', bad; END IF;
END $$;

-- 3d. A trip can only touch a tourist station if it has a station.
DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM clean.l3_piece_counts WHERE touches_tourist AND NOT has_a_station) THEN
        RAISE EXCEPTION '3d FAILED: tourist trip without a station';
    END IF;
END $$;

-- ---------------------------------------------------------------------------
-- 4. Results (casual trips). Shares are % of that year's casual trips unless stated.
-- ---------------------------------------------------------------------------

-- L3-1. Piece sizes, both years
SELECT trip_year, piece, sum(trip_count) AS trips,
       round(100.0 * sum(trip_count) / sum(sum(trip_count)) OVER (PARTITION BY trip_year), 1) AS pct_of_casual
FROM clean.l3_piece_counts WHERE member_casual = 'casual'
GROUP BY 1, 2 ORDER BY 1, 2;

-- L3-2. Tourist share per piece vs all casual trips (same per-trip measure), both bases
SELECT trip_year, coalesce(piece, 'ALL CASUAL') AS piece,
       round(100.0 * coalesce(sum(trip_count) FILTER (WHERE touches_tourist), 0) / sum(trip_count), 1) AS tourist_pct_all_trips,
       round(100.0 * coalesce(sum(trip_count) FILTER (WHERE touches_tourist), 0)
             / nullif(sum(trip_count) FILTER (WHERE has_a_station), 0), 1)                AS tourist_pct_with_station,
       round(100.0 * coalesce(sum(trip_count) FILTER (WHERE has_a_station), 0) / sum(trip_count), 1) AS pct_with_station
FROM clean.l3_piece_counts WHERE member_casual = 'casual'
GROUP BY GROUPING SETS ((trip_year, piece), (trip_year)) ORDER BY 1, 2;

-- L3-3. The tourist station list
SELECT trip_year, casual_rank, station, trips_casual FROM clean.l3_tourist_stations ORDER BY 1, 2;
