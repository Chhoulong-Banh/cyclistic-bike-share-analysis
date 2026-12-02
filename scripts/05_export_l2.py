"""
05_export_l2.py — Export the Level 2 summary tables to CSV for Tableau Public.

Phase:        Analyse (Level 2) → Share (dashboard page 2)
Usage:        python scripts/05_export_l2.py
Inputs:       clean.l2_segment_counts, clean.l2_station_stats, clean.l2_corridor_stats
              (built by sql/05_analyse_l2.sql); clean.l1_trip_counts, clean.l1_ride_length
              (sql/04_analyse_l1.sql); clean.rule_log; private/.env
Outputs:      exports/l2_segment_counts.csv, exports/l2_station_stats.csv,
              exports/l2_member_corridors.csv (detail, for checking),
              exports/l2_segment_sizes.csv, exports/l2_scorecard.csv (ready to chart)
              — all replaced each run
Side effects: none in the database — the session is READ ONLY. Only the three CSV files change.
Requires:     sql/05_analyse_l2.sql run (SETUP step 12)

Why: Tableau Public reads files, not databases. A saved export (not copied printouts) keeps
every dashboard number traceable to SQL. Aggregates only — no trip rows — allowed by the data
licence and the project's private-handling policy.

Design
- Segment counts are exported as counts with yes/no flags, not percentages: Tableau computes
  S1–S4, the unique total and the shares, so the dashboard can be checked against
  docs/analysis_results.md §2.
- Only MEMBER corridors are exported (about 90 a year), not all ~248,000 station pairs:
  the dashboard shows the member corridors, and the full table stays in the database.
- Two ready-to-chart files keep Tableau simple and the logic in SQL:
  l2_segment_sizes.csv — one row per year × rider type × segment (S1–S4, unique total), with the
  literal-window versions of S1, S4 and the unique total beside the decided ones;
  l2_scorecard.csv — every hypothesis verdict for 2024 and 2025 (same rules as L2-7 in
  sql/05_analyse_l2.sql), held/shifted. Verdicts are computed here in SQL, never in Tableau.
- Rows are sorted, so a re-export with unchanged data gives identical files.
- Each file is written to a temporary name and renamed only after the checks on ALL files
  pass: a failed run never leaves a half-written or mismatched set behind.
"""
import csv
import os
import sys
from pathlib import Path

# Make `import db` work when this file is run directly from any folder.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import db  # noqa: E402  (import after the path change above)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
REPO_ROOT = Path(__file__).resolve().parent.parent
EXPORT_DIR = REPO_ROOT / "exports"

REQUIRED = ["clean.l2_segment_counts", "clean.l2_station_stats", "clean.l2_corridor_stats",
            "clean.l1_trip_counts", "clean.l1_ride_length", "clean.rule_log"]

SEGMENT_SQL = """
SELECT trip_year,
       member_casual,
       in_s1::text              AS in_s1,
       in_s1_literal::text      AS in_s1_literal,
       in_s2::text              AS in_s2,
       in_s3::text              AS in_s3,
       (in_s1 AND (in_s2 OR in_s3))::text AS in_s4,
       (in_s1 OR in_s2 OR in_s3)::text    AS in_any_segment,
       has_a_station::text      AS has_a_station,
       corridor_eligible::text  AS corridor_eligible,
       trip_count
FROM clean.l2_segment_counts
ORDER BY trip_year, member_casual, in_s1, in_s1_literal, in_s2, in_s3, has_a_station,
         corridor_eligible
"""

STATION_SQL = """
SELECT trip_year,
       station,
       volume_rank,
       (volume_rank <= 50)::text           AS in_top_50,
       in_h2_set::text                     AS in_h2_set,
       trips_all,
       trips_casual,
       trips_member,
       round(100.0 * trips_member / trips_all, 1) AS member_share_pct
FROM clean.l2_station_stats
ORDER BY trip_year, volume_rank
"""

CORRIDOR_SQL = """
SELECT trip_year,
       station_a,
       station_b,
       station_a || ' <-> ' || station_b   AS corridor,
       trips_all,
       trips_casual,
       trips_member,
       round(100.0 * trips_member / trips_all, 1) AS member_share_pct
FROM clean.l2_corridor_stats
WHERE is_member_corridor
ORDER BY trip_year, trips_casual DESC, station_a, station_b
"""


# One row per year × rider type × segment; shares are computed in Tableau as
# SUM(trips) / SUM(rider_type_trips). "window" says which H1 window S1-based rows use.
SIZES_SQL = """
WITH t AS (
    SELECT trip_year, member_casual,
           sum(trip_count)                                                   AS total,
           sum(trip_count) FILTER (WHERE in_s1)                              AS s1,
           sum(trip_count) FILTER (WHERE in_s1_literal)                      AS s1_lit,
           sum(trip_count) FILTER (WHERE in_s2)                              AS s2,
           sum(trip_count) FILTER (WHERE in_s3)                              AS s3,
           sum(trip_count) FILTER (WHERE in_s1 AND (in_s2 OR in_s3))         AS s4,
           sum(trip_count) FILTER (WHERE in_s1_literal AND (in_s2 OR in_s3)) AS s4_lit,
           sum(trip_count) FILTER (WHERE in_s1 OR in_s2 OR in_s3)            AS uni,
           sum(trip_count) FILTER (WHERE in_s1_literal OR in_s2 OR in_s3)    AS uni_lit
    FROM clean.l2_segment_counts
    GROUP BY 1, 2
)
SELECT trip_year, member_casual, seg_order, segment, h1_window,
       coalesce(trips, 0) AS trips, total AS rider_type_trips
FROM t, LATERAL (VALUES
    (1, 'S1 When: weekday rush hours',  'decided 7-9 / 16-18',  s1),
    (2, 'S1 When: weekday rush hours',  'literal 7-8 / 16-17',  s1_lit),
    (3, 'S2 Where: H2 station set',     'n/a',                  s2),
    (4, 'S3 Route: member corridor',    'n/a',                  s3),
    (5, 'S4 Where + when',              'decided 7-9 / 16-18',  s4),
    (6, 'S4 Where + when',              'literal 7-8 / 16-17',  s4_lit),
    (7, 'Unique total: any segment',    'decided 7-9 / 16-18',  uni),
    (8, 'Unique total: any segment',    'literal 7-8 / 16-17',  uni_lit)
) v(seg_order, segment, h1_window, trips)
ORDER BY trip_year, member_casual, seg_order
"""

# Every hypothesis verdict, per year — the same rules as L2-7 in sql/05_analyse_l2.sql.
SCORECARD_SQL = """
WITH seg AS (
    SELECT trip_year, member_casual,
           100.0 * sum(trip_count) FILTER (WHERE in_s1)         / sum(trip_count) AS h1,
           100.0 * sum(trip_count) FILTER (WHERE in_s1_literal) / sum(trip_count) AS h1_lit,
           100.0 * sum(trip_count) FILTER (WHERE in_s2)         / sum(trip_count) AS h2
    FROM clean.l2_segment_counts GROUP BY 1, 2
), l1 AS (
    SELECT trip_year, member_casual,
           100.0 * sum(trip_count) FILTER (WHERE day_of_week IN (1, 7)) / sum(trip_count)                   AS wk,
           100.0 * sum(trip_count) FILTER (WHERE extract(month FROM trip_month) IN (6, 7, 8)) / sum(trip_count) AS su
    FROM clean.l1_trip_counts GROUP BY 1, 2
), med AS (
    SELECT trip_year, member_casual, median_min AS med
    FROM clean.l1_ride_length WHERE slice_type = 'all'
), v AS (
    SELECT c.trip_year,
           c.h1 AS c_h1, m.h1 AS m_h1, c.h1_lit AS c_h1l, m.h1_lit AS m_h1l, c.h2 AS c_h2, m.h2 AS m_h2,
           cl.wk AS c_wk, ml.wk AS m_wk, cl.su AS c_su, ml.su AS m_su, cm.med AS c_med, mm.med AS m_med
    FROM seg c
    JOIN seg m  ON m.trip_year  = c.trip_year AND m.member_casual  = 'member'
    JOIN l1 cl  ON cl.trip_year = c.trip_year AND cl.member_casual = 'casual'
    JOIN l1 ml  ON ml.trip_year = c.trip_year AND ml.member_casual = 'member'
    JOIN med cm ON cm.trip_year = c.trip_year AND cm.member_casual = 'casual'
    JOIN med mm ON mm.trip_year = c.trip_year AND mm.member_casual = 'member'
    WHERE c.member_casual = 'casual'
), r AS (
    -- gap = difference of the unrounded values, rounded once (not a difference of rounded values)
    SELECT trip_year, ord, hypothesis, measure, casual_value, member_value, gap, rule,
           CASE WHEN pass THEN 'PASS' ELSE 'FAIL' END AS verdict
    FROM v, LATERAL (VALUES
        (1, 'H1', 'Weekday rush-hour trips, decided window 7-9 / 16-18 (%)', round(c_h1, 1),  round(m_h1, 1),  round(c_h1 - m_h1, 1),   'casual >= 20',                 c_h1 >= 20),
        (2, 'H1', 'Weekday rush-hour trips, literal window 7-8 / 16-17 (%)', round(c_h1l, 1), round(m_h1l, 1), round(c_h1l - m_h1l, 1), 'casual >= 20',                 c_h1l >= 20),
        (3, 'H2', 'Trips at member-heavy busy stations (%)',                  round(c_h2, 1),  round(m_h2, 1),  round(c_h2 - m_h2, 1),   'casual >= 15',                 c_h2 >= 15),
        (4, 'H3', 'Weekend trips (%)',                                        round(c_wk, 1),  round(m_wk, 1),  round(c_wk - m_wk, 1),   'casual >= 33 and gap >= 10',   c_wk >= 33 AND c_wk - m_wk >= 10),
        (5, 'H3', 'Jun-Aug trips (%)',                                        round(c_su, 1),  round(m_su, 1),  round(c_su - m_su, 1),   'casual >= 30 and gap >= 10',   c_su >= 30 AND c_su - m_su >= 10),
        (6, 'H3', 'Median ride length (min)',                                 c_med,           m_med,           round(c_med - m_med, 2),  'casual >= member + 5',         c_med - m_med >= 5)
    ) x(ord, hypothesis, measure, casual_value, member_value, gap, rule, pass)
)
SELECT trip_year, ord, hypothesis, measure, casual_value, member_value,
       gap, rule, verdict,
       CASE WHEN min(verdict) OVER (PARTITION BY ord) = max(verdict) OVER (PARTITION BY ord)
            THEN 'held' ELSE 'shifted' END AS status_2024_2025
FROM r
ORDER BY ord, trip_year
"""


def export_query(cur, sql: str, target: Path) -> int:
    """Write the result of `sql` to a temporary file next to `target` as CSV with a header.

    Args:
        cur: an open psycopg cursor.
        sql: a SELECT statement.
        target: final CSV path; the data goes to `<target>.tmp` until the caller renames it.

    Returns:
        Number of data rows written.
    """
    tmp = target.with_suffix(".csv.tmp")
    with cur.copy(f"COPY ({sql}) TO STDOUT WITH (FORMAT csv, HEADER true)") as copy, \
            open(tmp, "wb") as out:
        for chunk in copy:
            out.write(chunk)
    with open(tmp, newline="", encoding="utf-8") as f:
        return sum(1 for _ in csv.reader(f)) - 1  # minus the header row


def remove_temp_files(*targets: Path) -> None:
    """Delete leftover temporary files so a failed run leaves only the old, complete CSVs."""
    for target in targets:
        target.with_suffix(".csv.tmp").unlink(missing_ok=True)


def read_rows(target: Path) -> list:
    """Read the temporary CSV for `target` back as a list of dicts."""
    with open(target.with_suffix(".csv.tmp"), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main() -> None:
    """Check the l2 tables, export three CSVs, verify the files, then replace the old ones."""
    EXPORT_DIR.mkdir(exist_ok=True)
    seg_csv = EXPORT_DIR / "l2_segment_counts.csv"
    st_csv = EXPORT_DIR / "l2_station_stats.csv"
    co_csv = EXPORT_DIR / "l2_member_corridors.csv"
    sz_csv = EXPORT_DIR / "l2_segment_sizes.csv"
    sc_csv = EXPORT_DIR / "l2_scorecard.csv"
    targets = (seg_csv, st_csv, co_csv, sz_csv, sc_csv)

    raw_con = db.get_engine().raw_connection()
    try:
        # Read-only session: this script can never change the database.
        raw_con.driver_connection.read_only = True
        with raw_con.cursor() as cur:
            # ---- Pre-checks: tables exist and are not stale -----------------------
            missing = []
            for name in REQUIRED:
                cur.execute("SELECT to_regclass(%s)", (name,))
                if cur.fetchone()[0] is None:
                    missing.append(name)
            if missing:
                sys.exit(f"Missing: {', '.join(missing)}. Run first: "
                         "python scripts/run_sql.py sql/05_analyse_l2.sql --allow-write")

            # Segment table must still cover every clean trip (same rule as check 4a).
            cur.execute("""
                SELECT (SELECT sum(trip_count) FROM clean.l2_segment_counts),
                       (SELECT rows FROM clean.rule_log WHERE step = 'KEPT (clean.trips)')""")
            segment_total, clean_total = cur.fetchone()
            if segment_total is None or segment_total != clean_total:
                sys.exit(f"Segment total {segment_total} ≠ clean trips {clean_total}: the l2 tables are "
                         "stale or incomplete. Re-run sql/05_analyse_l2.sql first. Nothing exported.")

            # Expected sizes, counted in the database, to compare with the files afterwards.
            cur.execute("SELECT count(*) FROM clean.l2_segment_counts")
            db_seg_rows = cur.fetchone()[0]
            cur.execute("SELECT count(*), sum(trips_all) FROM clean.l2_station_stats")
            db_st_rows, db_st_trips = cur.fetchone()
            cur.execute("SELECT count(*), coalesce(sum(trips_all), 0) FROM clean.l2_corridor_stats "
                        "WHERE is_member_corridor")
            db_co_rows, db_co_trips = cur.fetchone()

            # ---- Export to temporary files -----------------------------------------
            n_seg = export_query(cur, SEGMENT_SQL, seg_csv)
            n_st = export_query(cur, STATION_SQL, st_csv)
            n_co = export_query(cur, CORRIDOR_SQL, co_csv)
            n_sz = export_query(cur, SIZES_SQL, sz_csv)
            n_sc = export_query(cur, SCORECARD_SQL, sc_csv)
        raw_con.rollback()  # read-only: nothing to keep
    except SystemExit:
        remove_temp_files(*targets)
        raise
    except Exception as exc:
        remove_temp_files(*targets)
        # SQL errors are safe to show; connection errors may contain the host name.
        message = str(exc).splitlines()[0] if hasattr(exc, "sqlstate") else type(exc).__name__
        sys.exit(f"STOPPED: {message}. Old CSV files (if any) were left unchanged.")
    finally:
        raw_con.close()

    # ---- Post-checks on the FILES (not the database): complete and adding up --------
    seg = read_rows(seg_csv)
    st = read_rows(st_csv)
    co = read_rows(co_csv)
    sz = read_rows(sz_csv)
    sc = read_rows(sc_csv)
    file_seg_total = sum(int(r["trip_count"]) for r in seg)
    problems = []
    if n_seg != db_seg_rows:
        problems.append(f"segment rows: file {n_seg} vs database {db_seg_rows}")
    if file_seg_total != clean_total:
        problems.append(f"segment trip_count total: file {file_seg_total} vs clean trips {clean_total}")
    if n_st != db_st_rows or sum(int(r["trips_all"]) for r in st) != db_st_trips:
        problems.append(f"station rows/trips: file {n_st} vs database {db_st_rows}")
    if n_co != db_co_rows or sum(int(r["trips_all"]) for r in co) != db_co_trips:
        problems.append(f"member corridor rows/trips: file {n_co} vs database {db_co_rows}")
    # Every year must have exactly 50 stations flagged as top 50.
    for year in sorted({r["trip_year"] for r in st}):
        top = sum(1 for r in st if r["trip_year"] == year and r["in_top_50"] == "true")
        if top != 50:
            problems.append(f"{year}: {top} stations flagged in_top_50 (expected 50)")
    # Ready-to-chart files must agree with the detail file they come from.
    groups = {(r["trip_year"], r["member_casual"]) for r in seg}
    if n_sz != 8 * len(groups):
        problems.append(f"segment sizes: {n_sz} rows, expected {8 * len(groups)} (8 per year × rider type)")
    for year, who in groups:
        detail_total = sum(int(r["trip_count"]) for r in seg if (r["trip_year"], r["member_casual"]) == (year, who))
        detail_s1 = sum(int(r["trip_count"]) for r in seg
                        if (r["trip_year"], r["member_casual"]) == (year, who) and r["in_s1"] == "true")
        rows = [r for r in sz if (r["trip_year"], r["member_casual"]) == (year, who)]
        if any(int(r["rider_type_trips"]) != detail_total for r in rows) or \
                int(next(r for r in rows if r["seg_order"] == "1")["trips"]) != detail_s1:
            problems.append(f"segment sizes {year} {who}: totals or S1 differ from l2_segment_counts")
    years = {r["trip_year"] for r in seg}
    if n_sc != 6 * len(years) or {r["verdict"] for r in sc} - {"PASS", "FAIL"}:
        problems.append(f"scorecard: {n_sc} rows (expected {6 * len(years)}) or a verdict other than PASS/FAIL")
    if problems:
        remove_temp_files(*targets)
        sys.exit("STOPPED: exported files do not match the database — old files left unchanged:\n  "
                 + "\n  ".join(problems))

    # ---- All checks passed: replace the old files ---------------------------------
    for target in targets:
        os.replace(target.with_suffix(".csv.tmp"), target)
    print(f"exports/{seg_csv.name}: {n_seg:,} rows, {file_seg_total:,} trips (= clean.trips ✅)")
    print(f"exports/{st_csv.name}: {n_st:,} rows (stations per year, 50 flagged top-50 each ✅)")
    print(f"exports/{co_csv.name}: {n_co:,} rows (member corridors only) ✅")
    print(f"exports/{sz_csv.name}: {n_sz:,} rows (8 segments per year × rider type) ✅")
    print(f"exports/{sc_csv.name}: {n_sc:,} rows (6 verdicts per year) ✅")
    print("Next: open the CSVs in Tableau Public (Connect → Text file).")


if __name__ == "__main__":
    main()
