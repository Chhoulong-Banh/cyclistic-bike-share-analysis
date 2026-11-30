"""
02_load_raw.py — Load ONE raw Divvy CSV file into raw.trips.

Phase:        Prepare
Usage:        python scripts/02_load_raw.py "<path>/YYYYMM-divvy-tripdata.csv"
Inputs:       one CSV file (13 columns + header row); private/.env
Outputs:      rows in raw.trips; one row in raw.load_log; one status line
Side effects: replaces any earlier rows from the same file (never duplicates)
Requires:     python scripts/00_setup_db.py run once

Rules
- All-or-nothing per file: old rows for the file are deleted and new rows loaded in ONE
  transaction. If anything fails, the database is left exactly as it was.
- Raw stays raw: values are loaded as text, unchanged. Only src_file is added.
- Every attempt is logged in raw.load_log as ok / mismatch / failed.
"""
import csv
import re
import sys
import time
from pathlib import Path

# Make `import db` work when this file is run directly from any folder.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import db  # noqa: E402  (import after the path change above)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
# The 13 columns every Divvy file must have, in this order (checked by R2).
EXPECTED_HEADER = [
    "ride_id", "rideable_type", "started_at", "ended_at",
    "start_station_name", "start_station_id", "end_station_name", "end_station_id",
    "start_lat", "start_lng", "end_lat", "end_lng", "member_casual",
]
# Only official monthly file names are accepted. This stops a renamed copy
# (e.g. "202512-divvy-tripdata (1).csv") from being loaded as a second, separate file.
FILE_NAME_PATTERN = re.compile(r"^\d{6}-divvy-tripdata\.csv$")

# Target columns for COPY: the 13 source columns + the lineage column.
TARGET_COLUMNS = ", ".join(EXPECTED_HEADER + ["src_file"])


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def tables_ready(raw_con) -> bool:
    """Return True if raw.trips and raw.load_log exist (to_regclass is NULL when missing)."""
    with raw_con.cursor() as cur:
        cur.execute("SELECT to_regclass('raw.trips') IS NOT NULL "
                    "AND to_regclass('raw.load_log') IS NOT NULL")
        return cur.fetchone()[0]


def write_log(raw_con, src_file: str, csv_rows, rows_loaded, status: str,
              error_type, seconds: float) -> None:
    """Insert one row into raw.load_log. The caller decides when to commit."""
    with raw_con.cursor() as cur:
        cur.execute(
            "INSERT INTO raw.load_log "
            "(src_file, csv_rows, rows_loaded, status, error_type, seconds) "
            "VALUES (%s, %s, %s, %s, %s, %s)",
            (src_file, csv_rows, rows_loaded, status, error_type, round(seconds, 1)),
        )


# ---------------------------------------------------------------------------
# Main load
# ---------------------------------------------------------------------------
def load_file(csv_path: str) -> None:
    """Load one CSV file into raw.trips (all-or-nothing) and log the result.

    Args:
        csv_path: path to a YYYYMM-divvy-tripdata.csv file.

    Exits with code 1 if the load fails, after logging the failure.
    """
    path = Path(csv_path)
    src_file = path.name

    # --- Duplicate guard 1: only official file names --------------------------
    # (Guard 2 is in the loader logic: a re-run replaces the file's rows.
    #  Guard 3 is in the database: UNIQUE (src_file, ride_id) refuses any repeat.)
    if not FILE_NAME_PATTERN.match(src_file):
        sys.exit(f"{src_file}: refused — name must be YYYYMM-divvy-tripdata.csv "
                 "(a renamed copy would load the same trips twice).")
    start = time.time()
    csv_rows = None  # stays None if we fail before reading any rows

    # raw_connection() gives the underlying psycopg connection, needed for COPY.
    raw_con = db.get_engine().raw_connection()

    # --- Pre-flight: stop before touching anything if setup was not run ----
    if not tables_ready(raw_con):
        raw_con.close()
        sys.exit("Not set up yet: raw.trips / raw.load_log missing. "
                 "Run first:  python scripts/00_setup_db.py")

    try:
        with open(path, newline="", encoding="utf-8") as fh:
            reader = csv.reader(fh)  # handles quoted fields, e.g. "Clark St, & Lake"

            # --- Check the header before loading anything ------------------
            header = next(reader)
            if header != EXPECTED_HEADER:
                raise ValueError("header does not match the 13 expected columns")

            with raw_con.cursor() as cur:
                # --- Remove rows from an earlier load of this file ---------
                # Inside the same transaction: if the new load fails, this delete is undone too.
                cur.execute("DELETE FROM raw.trips WHERE src_file = %s", (src_file,))

                # --- Stream rows into the table with COPY -----------------
                # COPY sends rows in a stream (fast, low memory), unlike one INSERT per row.
                csv_rows = 0
                with cur.copy(f"COPY raw.trips ({TARGET_COLUMNS}) FROM STDIN") as copy:
                    for row in reader:
                        # Empty CSV field -> NULL (same as a standard CSV COPY), then add src_file.
                        copy.write_row([value if value != "" else None for value in row] + [src_file])
                        csv_rows += 1

                # --- Count what actually landed in the table --------------
                cur.execute("SELECT count(*) FROM raw.trips WHERE src_file = %s", (src_file,))
                rows_loaded = cur.fetchone()[0]

        # --- Log and commit together: data and its log row succeed as one unit ---
        status = "ok" if rows_loaded == csv_rows else "mismatch"
        write_log(raw_con, src_file, csv_rows, rows_loaded, status, None, time.time() - start)
        raw_con.commit()

        result = "matches CSV ✅" if status == "ok" else "MISMATCH ❌"
        print(f"{src_file}: {csv_rows:,} rows in CSV · {rows_loaded:,} loaded · "
              f"{result} · {time.time() - start:.0f} s")

    except Exception as exc:
        # --- Failure: undo everything from this file, then log the failure ---
        raw_con.rollback()
        try:
            write_log(raw_con, src_file, csv_rows, None, "failed",
                      type(exc).__name__, time.time() - start)
            raw_con.commit()
        except Exception:
            pass  # logging is best-effort; the important part (rollback) already happened
        # Error type only: full messages can contain the host name.
        print(f"{src_file}: FAILED ({type(exc).__name__}) — nothing loaded for this file. "
              "Fix and re-run.")
        sys.exit(1)

    finally:
        raw_con.close()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)  # wrong usage: show the header as help text
    load_file(sys.argv[1])
