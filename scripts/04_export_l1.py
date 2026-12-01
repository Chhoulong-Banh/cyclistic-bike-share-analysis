"""
04_export_l1.py — Export the Level 1 summary tables to CSV for Tableau Public.

Phase:        Analyse (Level 1) → Share (dashboard page 1)
Usage:        python scripts/04_export_l1.py
Inputs:       clean.l1_trip_counts, clean.l1_ride_length (built by sql/04_analyse_l1.sql);
              clean.rule_log; private/.env
Outputs:      exports/l1_trip_counts.csv, exports/l1_ride_length.csv (replaced each run)
Side effects: none in the database — the session is READ ONLY. Only the two CSV files change.
Requires:     sql/04_analyse_l1.sql run (SETUP step 10)

Why: Tableau Public cannot connect to a database; it reads files. Exporting with a saved
script (not by copying printed results) keeps every dashboard number traceable to SQL.
The CSVs hold aggregates only (no trip rows, no station names) — allowed by the data
licence and the project's private-handling policy.

Design
- Counts are exported, not percentages: Tableau computes the shares, so filters work,
  and the dashboard can be checked against docs/analysis_results.md §1.
- Medians come from clean.l1_ride_length: they cannot be rebuilt from counts.
- A few readable columns are added (month, season, day_name, is_weekend) using the
  data_notes §5 definitions, so the dashboard needs no business logic of its own.
- Rows are sorted, so a re-export with unchanged data gives an identical file (clean git diff).
- Each file is written to a temporary name and renamed only after its checks pass:
  a failed run never leaves a half-written CSV behind.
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

REQUIRED = ["clean.l1_trip_counts", "clean.l1_ride_length", "clean.rule_log"]

# Definitions as in docs/data_notes.md §5 (seasons, weekend = Sat + Sun, 1 = Sunday).
TRIP_COUNTS_SQL = """
SELECT
    trip_year,
    trip_month                                                   AS month_start,
    extract(month FROM trip_month)::int                          AS month,
    CASE WHEN extract(month FROM trip_month) IN (12, 1, 2) THEN 'Winter'
         WHEN extract(month FROM trip_month) IN (3, 4, 5)  THEN 'Spring'
         WHEN extract(month FROM trip_month) IN (6, 7, 8)  THEN 'Summer'
         ELSE 'Autumn' END                                       AS season,
    day_of_week,
    (ARRAY['Sun','Mon','Tue','Wed','Thu','Fri','Sat'])[day_of_week] AS day_name,
    (day_of_week IN (1, 7))::text                                AS is_weekend,
    start_hour,
    member_casual,
    rideable_type,
    has_start_station::text                                      AS has_start_station,
    has_end_station::text                                        AS has_end_station,
    trip_count
FROM clean.l1_trip_counts
ORDER BY trip_year, trip_month, day_of_week, start_hour, member_casual, rideable_type,
         has_start_station, has_end_station
"""

RIDE_LENGTH_SQL = """
SELECT trip_year, member_casual, slice_type, slice, trips, p25_min, median_min, p75_min
FROM clean.l1_ride_length
ORDER BY trip_year, member_casual,
         CASE slice_type WHEN 'all' THEN 1 WHEN 'day_type' THEN 2 ELSE 3 END,
         CASE slice WHEN 'Weekday' THEN 1 WHEN 'Weekend' THEN 2 WHEN 'Winter' THEN 3
                    WHEN 'Spring' THEN 4 WHEN 'Summer' THEN 5 WHEN 'Autumn' THEN 6 ELSE 0 END
"""


def export_query(cur, sql: str, target: Path) -> int:
    """Write the result of `sql` to `target` as CSV with a header row.

    Args:
        cur: an open psycopg cursor.
        sql: a SELECT statement.
        target: final CSV path; a temporary file is used until the caller renames it.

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


def main() -> None:
    """Check the summary tables, export both CSVs, verify the files, then replace the old ones."""
    EXPORT_DIR.mkdir(exist_ok=True)
    trips_csv = EXPORT_DIR / "l1_trip_counts.csv"
    length_csv = EXPORT_DIR / "l1_ride_length.csv"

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
                         "python scripts/run_sql.py sql/04_analyse_l1.sql --allow-write")

            # Summary must still match the clean table it was built from (same rule as check 3a).
            cur.execute("""
                SELECT (SELECT sum(trip_count) FROM clean.l1_trip_counts),
                       (SELECT rows FROM clean.rule_log WHERE step = 'KEPT (clean.trips)')""")
            summary_total, clean_total = cur.fetchone()
            if summary_total is None or summary_total != clean_total:
                sys.exit(f"Summary total {summary_total} ≠ clean trips {clean_total}: the l1 tables are "
                         "stale or incomplete. Re-run sql/04_analyse_l1.sql first. Nothing exported.")
            cur.execute("SELECT count(*) FROM clean.l1_trip_counts")
            db_rows_counts = cur.fetchone()[0]
            cur.execute("SELECT count(*) FROM clean.l1_ride_length")
            db_rows_length = cur.fetchone()[0]

            # ---- Export to temporary files -----------------------------------------
            n_counts = export_query(cur, TRIP_COUNTS_SQL, trips_csv)
            n_length = export_query(cur, RIDE_LENGTH_SQL, length_csv)
        raw_con.rollback()  # read-only: nothing to keep
    except SystemExit:
        remove_temp_files(trips_csv, length_csv)
        raise
    except Exception as exc:
        remove_temp_files(trips_csv, length_csv)
        # SQL errors are safe to show; connection errors may contain the host name.
        message = str(exc).splitlines()[0] if hasattr(exc, "sqlstate") else type(exc).__name__
        sys.exit(f"STOPPED: {message}. Old CSV files (if any) were left unchanged.")
    finally:
        raw_con.close()

    # ---- Post-checks on the FILES (not the database): complete and adding up --------
    tmp_counts = trips_csv.with_suffix(".csv.tmp")
    tmp_length = length_csv.with_suffix(".csv.tmp")
    with open(tmp_counts, newline="", encoding="utf-8") as f:
        file_total = sum(int(r["trip_count"]) for r in csv.DictReader(f))
    with open(tmp_length, newline="", encoding="utf-8") as f:
        file_all_trips = sum(int(r["trips"]) for r in csv.DictReader(f) if r["slice_type"] == "all")
    problems = []
    if n_counts != db_rows_counts:
        problems.append(f"l1_trip_counts rows: file {n_counts} vs database {db_rows_counts}")
    if file_total != clean_total:
        problems.append(f"trip_count total: file {file_total} vs clean trips {clean_total}")
    if n_length != db_rows_length:
        problems.append(f"l1_ride_length rows: file {n_length} vs database {db_rows_length}")
    if file_all_trips != clean_total:
        problems.append(f"ride-length 'all' trips: file {file_all_trips} vs clean trips {clean_total}")
    if problems:
        remove_temp_files(trips_csv, length_csv)
        sys.exit("STOPPED: exported files do not match the database — old files left unchanged:\n  "
                 + "\n  ".join(problems))

    # ---- All checks passed: replace the old files ---------------------------------
    os.replace(tmp_counts, trips_csv)
    os.replace(tmp_length, length_csv)
    print(f"exports/{trips_csv.name}: {n_counts:,} rows, {file_total:,} trips (= clean.trips ✅)")
    print(f"exports/{length_csv.name}: {n_length:,} rows, 'all' slices = {file_all_trips:,} trips ✅")
    print("Next: open the CSVs in Tableau Public (Connect → Text file).")


if __name__ == "__main__":
    main()
