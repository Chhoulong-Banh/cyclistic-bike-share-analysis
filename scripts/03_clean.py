"""
03_clean.py — Build the clean trip table (rules C1–C8) and check the reconciliation.

Phase:        Process
Usage:        python scripts/03_clean.py
Inputs:       raw.trips (loaded by 02_load_raw.py); ref.station_map; sql/03_clean.sql; private/.env
Outputs:      clean.trips_all, clean.trips (view), clean.rule_log; a reconciliation table
Side effects: rebuilds schema "clean" objects; raw.trips is only read
Requires:     scripts/00_setup_db.py run; all raw files loaded (raw.load_log: 24 files ok)

The whole build runs in ONE transaction: if anything fails, the previous clean
tables are left exactly as they were. The script then checks that
raw rows = rows removed by each rule + clean rows, and stops loudly if not.
Finally it lists station names that LOOK operational but have no decision in
ref.station_map yet — for review only; nothing is excluded automatically.
"""
import sys
import time
from pathlib import Path

# Make `import db` work when this file is run directly from any folder.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import db  # noqa: E402  (import after the path change above)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
REPO_ROOT = Path(__file__).resolve().parent.parent
CLEAN_SQL = REPO_ROOT / "sql" / "03_clean.sql"

# Objects that must exist before the build (created by 00_setup_db.py).
REQUIRED = ["raw.trips", "ref.station_map"]

# Words that suggest a non-customer location. Used ONLY to list names for review:
# a match is not proof (e.g. "Mobile Ave" is a street), so nothing is excluded by it.
REVIEW_PATTERN = "(depot|warehouse|repair|test|base|mobile|divvy|lab|valet|hq)"


def main() -> None:
    """Run sql/03_clean.sql, then print and verify the reconciliation."""
    from sqlalchemy import text

    start = time.time()
    engine = db.get_engine()

    # --- Pre-flight: stop before building if setup was not run ---------------
    with engine.connect() as con:
        missing = [name for name in REQUIRED
                   if not con.execute(text("SELECT to_regclass(:n) IS NOT NULL"), {"n": name}).scalar()]
    if missing:
        sys.exit(f"Not set up yet: {', '.join(missing)} missing. "
                 "Run first:  python scripts/00_setup_db.py")

    # --- Build: one transaction for the whole SQL file ----------------------
    # engine.begin() commits at the end of the block, or rolls back on any error.
    print("Building clean tables (can take several minutes on a small server) ...")
    try:
        with engine.begin() as con:
            con.exec_driver_sql(CLEAN_SQL.read_text(encoding="utf-8"))
    except Exception as exc:
        # Error type only: full messages can contain the host name.
        sys.exit(f"Build FAILED ({type(exc).__name__}) — nothing changed. "
                 "Run the SQL in a query window to see the full error.")
    print(f"Build done in {time.time() - start:.0f} s\n")

    with engine.connect() as con:
        # --- Reconciliation: raw -> each rule -> clean ------------------------
        raw_rows = con.execute(text("SELECT count(*) FROM raw.trips")).scalar()
        steps = con.execute(text(
            "SELECT step, rows, casual_rows, member_rows FROM clean.rule_log ORDER BY step")).fetchall()

        print(f"{'Step':<34}{'rows':>12}{'casual':>12}{'member':>12}")
        print(f"{'raw.trips':<34}{raw_rows:>12,}")
        for step, rows, casual, member in steps:
            sign = "  " if step.startswith("KEPT") else "− "
            print(f"{sign + step:<34}{rows:>12,}{casual:>12,}{member:>12,}")

        # Every raw row is either removed by exactly one rule or kept.
        accounted = sum(row[1] for row in steps)
        if accounted != raw_rows:
            sys.exit(f"\nRECONCILIATION FAILED: raw {raw_rows:,} vs accounted {accounted:,}")
        print(f"\nReconciliation ✅  raw {raw_rows:,} = removed + kept")

        # --- Info: coordinates that were present but not valid numbers (C4) ---
        bad_coords = con.execute(text("""
            SELECT count(*) FROM raw.trips r JOIN clean.trips_all c USING (ride_id, src_file)
            WHERE (r.start_lat IS NOT NULL AND c.start_lat IS NULL)
               OR (r.end_lat   IS NOT NULL AND c.end_lat   IS NULL)""")).scalar()
        print(f"Coordinates present but not numeric (set to NULL): {bad_coords:,}")

        # --- Review list: operational-looking names with no decision yet -------
        to_review = con.execute(text(f"""
            SELECT name, sum(n) AS trips FROM (
                SELECT start_station_name AS name, count(*) AS n FROM raw.trips GROUP BY 1
                UNION ALL
                SELECT end_station_name, count(*) FROM raw.trips GROUP BY 1) s
            WHERE name ~* '{REVIEW_PATTERN}'
              AND name NOT IN (SELECT raw_name FROM ref.station_map)
            GROUP BY 1 ORDER BY 2 DESC""")).fetchall()
        if to_review:
            print("\nStations to REVIEW (look operational, no decision in ref.station_map):")
            for name, trips in to_review:
                print(f"  {trips:>8,}  {name}")
            print("Add a row for each to sql/02_ref_station_map.sql, then re-run setup and this script.")
        else:
            print("Stations to review: none")


if __name__ == "__main__":
    main()
