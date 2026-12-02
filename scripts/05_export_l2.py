"""
05_export_l2.py — Export the Level 2 summary tables to CSV for Tableau Public.

Phase:        Analyse (Level 2) → Share (dashboard page 2)
Usage:        python scripts/05_export_l2.py
Inputs:       clean.l2_segment_counts, clean.l2_station_stats, clean.l2_corridor_stats
              (built by sql/05_analyse_l2.sql); clean.rule_log; private/.env
Outputs:      exports/l2_segment_counts.csv, exports/l2_station_stats.csv,
              exports/l2_member_corridors.csv (replaced each run)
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
            "clean.rule_log"]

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
    targets = (seg_csv, st_csv, co_csv)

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
    print("Next: open the CSVs in Tableau Public (Connect → Text file).")


if __name__ == "__main__":
    main()
