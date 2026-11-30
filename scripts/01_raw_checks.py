"""
01_raw_checks.py — Raw-data checks R1–R10 on the Divvy CSV files.

Phase:        Prepare (before cleaning)
Usage:        python scripts/01_raw_checks.py load  "<data_dir>" "<work_dir>/raw.duckdb"
              python scripts/01_raw_checks.py check "<data_dir>" "<work_dir>/raw.duckdb" <out.md>
Inputs:       folder of YYYYMM-divvy-tripdata.csv files
Outputs:      load  -> a local DuckDB file (scratch copy, outside the repo)
              check -> a markdown report of counts only (no trip-level data)
Side effects: none on the CSV files (read-only)
Requires:     pip install -r requirements.txt (duckdb)

Why DuckDB: it queries 11M+ rows on a laptop in seconds without a database server.
Why all columns as text: so the checks see values exactly as delivered — a value
that does not parse is counted, not silently converted.
"""
import csv
import datetime as dt
import glob
import os
import sys

import duckdb

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
FILE_PATTERN = "*-divvy-tripdata.csv"

# The 13 columns every file must have, in this order (R2).
EXPECTED_HEADER = [
    "ride_id", "rideable_type", "started_at", "ended_at",
    "start_station_name", "start_station_id", "end_station_name", "end_station_id",
    "start_lat", "start_lng", "end_lat", "end_lng", "member_casual",
]
# Station and coordinate columns checked for blanks (R8).
LOCATION_COLUMNS = EXPECTED_HEADER[4:12]

# US daylight-saving change dates for Chicago in the data period (R7).
DST_DATES = {"spring": ["2024-03-10", "2025-03-09"], "fall": ["2024-11-03", "2025-11-02"]}

# DuckDB limits: keep memory low so it runs on small machines.
DUCKDB_SETTINGS = "SET memory_limit='2GB'; SET threads=2; SET preserve_insertion_order=false;"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def connect(db_path: str) -> duckdb.DuckDBPyConnection:
    """Open (or create) the local DuckDB file with the memory limits applied."""
    con = duckdb.connect(db_path)
    con.execute(DUCKDB_SETTINGS)
    return con


def csv_files(data_dir: str) -> list:
    """Return the Divvy CSV files in data_dir, sorted by name (= by month)."""
    return sorted(glob.glob(os.path.join(data_dir, FILE_PATTERN)))


def md_table(columns: list, rows: list) -> str:
    """Format rows as a markdown table. Integers get thousands separators."""
    lines = ["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
    for row in rows:
        cells = [f"{v:,}" if isinstance(v, int) else str(v) for v in row]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Load: CSV files -> one local DuckDB table
# ---------------------------------------------------------------------------
def load(data_dir: str, db_path: str) -> None:
    """Load every CSV into table `raw` (all text) and add src_month from the file name."""
    files = csv_files(data_dir)
    con = connect(db_path)
    con.execute("DROP TABLE IF EXISTS raw")  # rebuild from scratch on every load
    # all_varchar=true: read every column as text. filename=true: keep the source file name,
    # from which src_month (YYYYMM) is taken.
    con.execute(f"""
        CREATE TABLE raw AS
        SELECT *, regexp_extract(filename, '(\\d{{6}})-divvy', 1) AS src_month
        FROM read_csv({files}, all_varchar=true, header=true, filename=true)
    """)
    total = con.execute("SELECT count(*) FROM raw").fetchone()[0]
    print("loaded files:", len(files), "rows:", total)


# ---------------------------------------------------------------------------
# Checks R1–R10. Each returns a list of markdown lines for the report.
# `q` runs a query and returns all rows.
# ---------------------------------------------------------------------------
def r1_row_counts(q) -> list:
    """R1: rows per file — the baseline that every later stage must reconcile to."""
    rows = q("SELECT src_month, count(*) FROM raw GROUP BY 1 ORDER BY 1")
    return ["## R1 Row count per file", md_table(["file month", "rows"], rows),
            f"\nTotal: {sum(r[1] for r in rows):,}\n"]


def r2_headers(data_dir: str) -> list:
    """R2: header of each file read directly (not via DuckDB) and compared with EXPECTED_HEADER."""
    mismatches = []
    for path in csv_files(data_dir):
        with open(path, newline="", encoding="utf-8") as fh:
            header = next(csv.reader(fh))
        if header != EXPECTED_HEADER:
            mismatches.append((os.path.basename(path), ", ".join(header)))
    body = "All files match." if not mismatches else md_table(["file", "header"], mismatches)
    return ["## R2 Columns (names + order vs expected 13)", body, ""]


def r3_ride_id(q) -> list:
    """R3: null ride_id, and duplicates within one file and across all files."""
    nulls = q("SELECT count(*) FROM raw WHERE ride_id IS NULL OR trim(ride_id) = ''")[0][0]
    # "extra copies" = rows beyond the first for each repeated ride_id
    within = q("""SELECT coalesce(sum(c - 1), 0) FROM (
                    SELECT src_month, ride_id, count(*) c FROM raw GROUP BY 1, 2 HAVING c > 1)""")[0][0]
    across = q("""SELECT coalesce(sum(c - 1), 0) FROM (
                    SELECT ride_id, count(*) c FROM raw GROUP BY 1 HAVING c > 1)""")[0][0]
    rows = [("null/blank", int(nulls)), ("extra copies within a file", int(within)),
            ("extra copies across all files", int(across))]
    return ["## R3 `ride_id` nulls and duplicates", md_table(["check", "rows"], rows), ""]


def r4_timestamps(q) -> list:
    """R4: timestamps that do not parse, and end before / equal to start."""
    r = q("SELECT sum((s IS NULL)::INT), sum((e IS NULL)::INT), "
          "sum((e < s)::INT), sum((e = s)::INT) FROM t")[0]
    rows = [("started_at not parseable", int(r[0])), ("ended_at not parseable", int(r[1])),
            ("ended_at < started_at", int(r[2])), ("ended_at = started_at", int(r[3]))]
    return ["## R4 Timestamps", md_table(["check", "rows"], rows), ""]


def r5_categories(q) -> list:
    """R5: every distinct value of the two category columns, with counts."""
    bikes = q("SELECT coalesce(rideable_type, '<null>'), count(*) FROM raw GROUP BY 1 ORDER BY 2 DESC")
    users = q("SELECT coalesce(member_casual, '<null>'), count(*) FROM raw GROUP BY 1 ORDER BY 2 DESC")
    return ["## R5 Category values", "**rideable_type**", md_table(["value", "rows"], bikes),
            "\n**member_casual**", md_table(["value", "rows"], users), ""]


def r6_durations(q) -> list:
    """R6: trip length in minutes by rider type — negatives, < 1 min, > 24 h, median, max."""
    rows = q("""
        WITH d AS (
            SELECT member_casual m, date_diff('second', s, e) / 60.0 AS mins
            FROM t WHERE s IS NOT NULL AND e IS NOT NULL)
        SELECT m, count(*), sum((mins < 0)::INT), sum((mins >= 0 AND mins < 1)::INT),
               sum((mins > 1440)::INT), round(quantile_cont(mins, 0.5), 1), round(max(mins), 1)
        FROM d GROUP BY 1 ORDER BY 1""")
    rows = [(m, int(n), int(neg), int(short), int(long_), med, mx)
            for m, n, neg, short, long_, med, mx in rows]
    cols = ["member_casual", "rows", "< 0", "0–1", "> 24 h", "median", "max"]
    return ["## R6 Duration (minutes, raw)", md_table(cols, rows), ""]


def r7_daylight_saving(q) -> list:
    """R7: effects of clock changes. Spring: 02:00–02:59 does not exist.
    Fall: 01:00–01:59 happens twice, which can make durations negative."""
    spring = ",".join(f"DATE '{d}'" for d in DST_DATES["spring"])
    fall = ",".join(f"DATE '{d}'" for d in DST_DATES["fall"])
    r = q(f"""SELECT
        sum((s::DATE IN ({spring}) AND hour(s) = 2)::INT),
        sum((s::DATE IN ({fall}) AND e < s)::INT),
        sum((s::DATE IN ({fall}) AND hour(s) IN (1, 2))::INT) FROM t""")[0]
    rows = [("starts in non-existent 02:00 hour (spring)", int(r[0])),
            ("negative duration on fall-back days", int(r[1])),
            ("starts 01:00–02:59 on fall-back days (ambiguous hour, info)", int(r[2]))]
    return ["## R7 Daylight saving", md_table(["check", "rows"], rows), ""]


def r8_location_blanks(q) -> list:
    """R8: blank station/coordinate fields, split by bike type (e-bikes can park off-station)."""
    blanks = ", ".join(f"sum(({c} IS NULL OR trim({c}) = '')::INT)" for c in LOCATION_COLUMNS)
    rows = q(f"SELECT rideable_type, count(*), {blanks} FROM raw GROUP BY 1 ORDER BY 1")
    rows = [(r[0],) + tuple(int(v) for v in r[1:]) for r in rows]
    return ["## R8 Station / coordinate blanks (by rideable_type)",
            md_table(["rideable_type", "rows"] + LOCATION_COLUMNS, rows), ""]


def r9_station_ids(q) -> list:
    """R9: does each station ID map to one name, and each name to one ID?"""
    rows = []
    for side in ("start", "end"):
        ids_multi = q(f"""SELECT count(*) FROM (
            SELECT {side}_station_id FROM raw WHERE {side}_station_id <> ''
            GROUP BY 1 HAVING count(DISTINCT {side}_station_name) > 1)""")[0][0]
        names_multi = q(f"""SELECT count(*) FROM (
            SELECT {side}_station_name FROM raw WHERE {side}_station_name <> ''
            GROUP BY 1 HAVING count(DISTINCT {side}_station_id) > 1)""")[0][0]
        n_ids = q(f"SELECT count(DISTINCT {side}_station_id) FROM raw")[0][0]
        n_names = q(f"SELECT count(DISTINCT {side}_station_name) FROM raw")[0][0]
        rows.append((side, int(n_ids), int(ids_multi), int(n_names), int(names_multi)))
    cols = ["side", "distinct IDs", "IDs with >1 name", "distinct names", "names with >1 ID"]
    return ["## R9 Station name ↔ ID", md_table(cols, rows), ""]


def r10_month_edges(q) -> list:
    """R10: trips whose start or end month differs from the file's month (shows filing rule)."""
    rows = q("""SELECT src_month,
                       sum((strftime(s, '%Y%m') <> src_month)::INT),
                       sum((strftime(e, '%Y%m') <> src_month)::INT)
                FROM t GROUP BY 1 ORDER BY 1""")
    rows = [(m, int(a), int(b)) for m, a, b in rows]
    return ["## R10 Month edges (trips whose start/end month ≠ file month)",
            md_table(["file month", "start outside", "end outside"], rows), ""]


# ---------------------------------------------------------------------------
# Check: run all checks and write the report
# ---------------------------------------------------------------------------
def check(data_dir: str, db_path: str, out_md: str) -> None:
    """Run R1–R10 against the loaded DuckDB table and write a markdown report."""
    con = connect(db_path)

    def q(sql: str) -> list:
        return con.execute(sql).fetchall()

    # View `t` adds parsed timestamps s / e. try_cast returns NULL when a value does not
    # parse, so bad values are counted in R4 instead of stopping the script.
    con.execute("""CREATE OR REPLACE TEMP VIEW t AS SELECT *,
        try_cast(started_at AS TIMESTAMP) AS s, try_cast(ended_at AS TIMESTAMP) AS e FROM raw""")

    report = [f"# Raw checks R1–R10 — results\n\nRun: {dt.datetime.now():%Y-%m-%d %H:%M} · "
              "script `scripts/01_raw_checks.py` · aggregates only.\n"]
    report += r1_row_counts(q)
    report += r2_headers(data_dir)
    report += r3_ride_id(q)
    report += r4_timestamps(q)
    report += r5_categories(q)
    report += r6_durations(q)
    report += r7_daylight_saving(q)
    report += r8_location_blanks(q)
    report += r9_station_ids(q)
    report += r10_month_edges(q)

    with open(out_md, "w", encoding="utf-8") as fh:
        fh.write("\n".join(report) + "\n")
    print("wrote", out_md)


# ---------------------------------------------------------------------------
# Command line
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    if len(sys.argv) < 4 or sys.argv[1] not in ("load", "check"):
        sys.exit(__doc__)  # wrong usage: show the header as help text
    if sys.argv[1] == "load":
        load(sys.argv[2], sys.argv[3])
    else:
        if len(sys.argv) != 5:
            sys.exit(__doc__)
        check(sys.argv[2], sys.argv[3], sys.argv[4])
