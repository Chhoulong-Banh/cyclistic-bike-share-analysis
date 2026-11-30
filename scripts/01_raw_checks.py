"""Prepare R1–R10: raw-data checks. Read-only — changes nothing in the source files.

Usage:
    python scripts/01_raw_checks.py load  <data_dir> <db_path>
    python scripts/01_raw_checks.py check <data_dir> <db_path> <out_md>

load  : loads every CSV as text (all_varchar) into a local DuckDB file, keeping the file name.
check : runs R1–R10 and writes a markdown report of aggregates only.
"""
import csv, glob, os, sys, datetime as dt
import duckdb

EXPECTED = ["ride_id","rideable_type","started_at","ended_at","start_station_name","start_station_id",
            "end_station_name","end_station_id","start_lat","start_lng","end_lat","end_lng","member_casual"]
DST = {"spring": ["2024-03-10", "2025-03-09"], "fall": ["2024-11-03", "2025-11-02"]}  # US/Chicago


def connect(db):
    con = duckdb.connect(db)
    con.execute("SET memory_limit='2GB'; SET threads=2; SET preserve_insertion_order=false;")
    return con


def load(data_dir, db):
    files = sorted(glob.glob(os.path.join(data_dir, "*-divvy-tripdata.csv")))
    con = connect(db)
    con.execute("DROP TABLE IF EXISTS raw")
    con.execute(f"""CREATE TABLE raw AS
        SELECT *, regexp_extract(filename, '(\\d{{6}})-divvy', 1) AS src_month
        FROM read_csv({[f for f in files]}, all_varchar=true, header=true, filename=true)""")
    print("loaded files:", len(files), "rows:", con.execute("SELECT count(*) FROM raw").fetchone()[0])


def md_table(cols, rows):
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    out += ["| " + " | ".join(f"{v:,}" if isinstance(v, int) else str(v) for v in r) + " |" for r in rows]
    return "\n".join(out)


def check(data_dir, db, out_md):
    con = connect(db)
    q = lambda s: con.execute(s).fetchall()
    rep = [f"# Raw checks R1–R10 — results\n\nRun: {dt.datetime.now():%Y-%m-%d %H:%M} · script `scripts/01_raw_checks.py` · aggregates only.\n"]

    # Typed view; try_cast returns NULL when a value does not parse
    con.execute("""CREATE OR REPLACE TEMP VIEW t AS SELECT *,
        try_cast(started_at AS TIMESTAMP) AS s, try_cast(ended_at AS TIMESTAMP) AS e FROM raw""")

    # R1
    r1 = q("SELECT src_month, count(*) FROM raw GROUP BY 1 ORDER BY 1")
    rep += ["## R1 Row count per file", md_table(["file month", "rows"], r1),
            f"\nTotal: {sum(r[1] for r in r1):,}\n"]

    # R2 headers read directly from each file
    bad = []
    for f in sorted(glob.glob(os.path.join(data_dir, "*-divvy-tripdata.csv"))):
        with open(f, newline="", encoding="utf-8") as fh:
            hdr = next(csv.reader(fh))
        if hdr != EXPECTED:
            bad.append((os.path.basename(f), ", ".join(hdr)))
    rep += ["## R2 Columns (names + order vs expected 13)",
            "All files match." if not bad else md_table(["file", "header"], bad), ""]

    # R3
    n_null = q("SELECT count(*) FROM raw WHERE ride_id IS NULL OR trim(ride_id)=''")[0][0]
    d_within = q("SELECT coalesce(sum(c-1),0) FROM (SELECT src_month, ride_id, count(*) c FROM raw GROUP BY 1,2 HAVING c>1)")[0][0]
    d_all = q("SELECT coalesce(sum(c-1),0) FROM (SELECT ride_id, count(*) c FROM raw GROUP BY 1 HAVING c>1)")[0][0]
    rep += ["## R3 `ride_id` nulls and duplicates",
            md_table(["check", "rows"], [("null/blank", int(n_null)), ("extra copies within a file", int(d_within)),
                                         ("extra copies across all files", int(d_all))]), ""]

    # R4
    r4 = q("""SELECT sum((s IS NULL)::INT), sum((e IS NULL)::INT), sum((e < s)::INT), sum((e = s)::INT) FROM t""")[0]
    rep += ["## R4 Timestamps", md_table(["check", "rows"], [("started_at not parseable", int(r4[0])),
            ("ended_at not parseable", int(r4[1])), ("ended_at < started_at", int(r4[2])), ("ended_at = started_at", int(r4[3]))]), ""]

    # R5
    rep += ["## R5 Category values", "**rideable_type**",
            md_table(["value", "rows"], q("SELECT coalesce(rideable_type,'<null>'), count(*) FROM raw GROUP BY 1 ORDER BY 2 DESC")),
            "\n**member_casual**",
            md_table(["value", "rows"], q("SELECT coalesce(member_casual,'<null>'), count(*) FROM raw GROUP BY 1 ORDER BY 2 DESC")), ""]

    # R6 minutes
    r6 = q("""WITH d AS (SELECT member_casual m, date_diff('second', s, e)/60.0 AS mins FROM t WHERE s IS NOT NULL AND e IS NOT NULL)
              SELECT m, count(*), sum((mins<0)::INT), sum((mins>=0 AND mins<1)::INT), sum((mins>1440)::INT),
                     round(quantile_cont(mins,0.5),1), round(max(mins),1) FROM d GROUP BY 1 ORDER BY 1""")
    rep += ["## R6 Duration (minutes, raw)", md_table(["member_casual", "rows", "< 0", "0–1", "> 24 h", "median", "max"],
            [(a, int(b), int(c), int(d), int(e), f, g) for a, b, c, d, e, f, g in r6]), ""]

    # R7
    sp = ",".join(f"DATE '{x}'" for x in DST["spring"]); fa = ",".join(f"DATE '{x}'" for x in DST["fall"])
    r7 = q(f"""SELECT
        sum((s::DATE IN ({sp}) AND hour(s)=2)::INT),
        sum((s::DATE IN ({fa}) AND e < s)::INT),
        sum((s::DATE IN ({fa}) AND hour(s) IN (1,2))::INT) FROM t""")[0]
    rep += ["## R7 Daylight saving", md_table(["check", "rows"], [
            ("starts in non-existent 02:00 hour (spring)", int(r7[0])),
            ("negative duration on fall-back days", int(r7[1])),
            ("starts 01:00–02:59 on fall-back days (ambiguous hour, info)", int(r7[2]))]), ""]

    # R8
    cols = EXPECTED[4:12]
    sel = ", ".join(f"sum(({c} IS NULL OR trim({c})='')::INT)" for c in cols)
    r8 = q(f"SELECT rideable_type, count(*), {sel} FROM raw GROUP BY 1 ORDER BY 1")
    rep += ["## R8 Station / coordinate blanks (by rideable_type)",
            md_table(["rideable_type", "rows"] + cols, [tuple(int(v) if isinstance(v, (int, float)) and i else v for i, v in enumerate(r)) for r in r8]), ""]

    # R9
    r9 = []
    for side in ("start", "end"):
        id_multi = q(f"SELECT count(*) FROM (SELECT {side}_station_id FROM raw WHERE {side}_station_id<>'' GROUP BY 1 HAVING count(DISTINCT {side}_station_name)>1)")[0][0]
        nm_multi = q(f"SELECT count(*) FROM (SELECT {side}_station_name FROM raw WHERE {side}_station_name<>'' GROUP BY 1 HAVING count(DISTINCT {side}_station_id)>1)")[0][0]
        n_ids = q(f"SELECT count(DISTINCT {side}_station_id) FROM raw")[0][0]
        n_nm = q(f"SELECT count(DISTINCT {side}_station_name) FROM raw")[0][0]
        r9 += [(side, int(n_ids), int(id_multi), int(n_nm), int(nm_multi))]
    rep += ["## R9 Station name ↔ ID", md_table(["side", "distinct IDs", "IDs with >1 name", "distinct names", "names with >1 ID"], r9), ""]

    # R10
    r10 = q("""SELECT src_month, sum((strftime(s,'%Y%m') <> src_month)::INT) AS start_outside,
               sum((strftime(e,'%Y%m') <> src_month)::INT) AS end_outside FROM t GROUP BY 1 ORDER BY 1""")
    rep += ["## R10 Month edges (trips whose start/end month ≠ file month)",
            md_table(["file month", "start outside", "end outside"], [(a, int(b), int(c)) for a, b, c in r10]), ""]

    with open(out_md, "w", encoding="utf-8") as fh:
        fh.write("\n".join(rep) + "\n")
    print("wrote", out_md)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "load":
        load(sys.argv[2], sys.argv[3])
    elif cmd == "check":
        check(sys.argv[2], sys.argv[3], sys.argv[4])
