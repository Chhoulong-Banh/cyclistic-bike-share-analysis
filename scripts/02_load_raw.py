"""Prepare: load ONE raw CSV file into raw.trips. Run once per file.

Usage:
    python scripts/02_load_raw.py "<path to YYYYMM-divvy-tripdata.csv>"

Rules
- All-or-nothing per file: the file's old rows are deleted and the new rows loaded in ONE
  transaction. If anything fails, nothing changes. Safe to re-run the same file.
- Raw stays raw: every value is loaded as text, unchanged; only src_file is added.
- Every attempt is logged in raw.load_log (ok / mismatch / failed).
Requires: sql/01_load.sql run once; private/.env (see docs/SETUP.md).
"""
import csv, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import db  # noqa: E402

EXPECTED = ["ride_id", "rideable_type", "started_at", "ended_at", "start_station_name", "start_station_id",
            "end_station_name", "end_station_id", "start_lat", "start_lng", "end_lat", "end_lng", "member_casual"]
COLS = ", ".join(EXPECTED + ["src_file"])


def log(raw_con, src, csv_rows, loaded, status, err, secs):
    with raw_con.cursor() as cur:
        cur.execute("INSERT INTO raw.load_log (src_file, csv_rows, rows_loaded, status, error_type, seconds) "
                    "VALUES (%s, %s, %s, %s, %s, %s)", (src, csv_rows, loaded, status, err, round(secs, 1)))


def load(path):
    path = Path(path)
    src = path.name
    t0 = time.time()
    engine = db.get_engine()
    csv_rows = None
    raw_con = engine.raw_connection()          # psycopg connection (needed for COPY)
    try:
        with open(path, newline="", encoding="utf-8") as fh:
            reader = csv.reader(fh)
            header = next(reader)
            if header != EXPECTED:
                raise ValueError("header does not match the 13 expected columns")
            with raw_con.cursor() as cur:
                cur.execute("DELETE FROM raw.trips WHERE src_file = %s", (src,))
                csv_rows = 0
                with cur.copy(f"COPY raw.trips ({COLS}) FROM STDIN") as cp:
                    for row in reader:
                        # empty CSV fields -> NULL, same as a plain COPY ... CSV would do
                        cp.write_row([v if v != "" else None for v in row] + [src])
                        csv_rows += 1
                cur.execute("SELECT count(*) FROM raw.trips WHERE src_file = %s", (src,))
                loaded = cur.fetchone()[0]
        status = "ok" if loaded == csv_rows else "mismatch"
        log(raw_con, src, csv_rows, loaded, status, None, time.time() - t0)
        raw_con.commit()                        # data + log committed together
        mark = "matches CSV ✅" if status == "ok" else "MISMATCH ❌"
        print(f"{src}: {csv_rows:,} rows in CSV · {loaded:,} loaded · {mark} · {time.time() - t0:.0f} s")
    except Exception as exc:
        raw_con.rollback()                      # nothing from this file is kept
        try:
            log(raw_con, src, csv_rows, None, "failed", type(exc).__name__, time.time() - t0)
            raw_con.commit()
        except Exception:
            pass
        # Print the error type only: full messages can contain the host name.
        print(f"{src}: FAILED ({type(exc).__name__}) — nothing loaded for this file. Fix and re-run.")
        sys.exit(1)
    finally:
        raw_con.close()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    load(sys.argv[1])
