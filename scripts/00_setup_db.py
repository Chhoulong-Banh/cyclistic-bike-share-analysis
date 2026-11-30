"""
00_setup_db.py — Create the database objects this project needs.

Phase:        Prepare (run once per database; safe to run again)
Usage:        python scripts/00_setup_db.py
Inputs:       private/.env (DB_* settings); SQL files listed in SQL_FILES
Outputs:      one status line per step
Side effects: creates schemas raw / ref / clean and the raw + ref tables if missing;
              upserts ref.station_map rows; never changes or duplicates trip data
Requires:     pip install -r requirements.txt; a database the user can connect to

Steps (stops at the first problem with a plain-language message):
  1. Connect using private/.env
  2. Check the user may create schemas (or all schemas already exist)
  3. Run each SQL file in SQL_FILES
  4. Confirm the required tables exist
"""
import sys
from pathlib import Path

# Make `import db` work when this file is run directly from any folder.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import db  # noqa: E402  (import after the path change above)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
REPO_ROOT = Path(__file__).resolve().parent.parent

# SQL files run in this order. Add new setup files here. (The heavy clean build, sql/03_clean.sql, runs separately via 03_clean.py.)
SQL_FILES = [
    REPO_ROOT / "sql" / "00_schemas.sql",          # raw, ref, clean
    REPO_ROOT / "sql" / "01_load.sql",             # raw tables + duplicate guard
    REPO_ROOT / "sql" / "02_ref_station_map.sql",  # station decisions (upsert)
]
# Schemas this project uses (created by 00_schemas.sql).
SCHEMAS = ["raw", "ref", "clean"]

# Tables that must exist after setup; checked in step 4.
REQUIRED_TABLES = ["raw.trips", "raw.load_log", "ref.station_map"]


def main() -> None:
    """Run setup steps 1–4; exit with a message at the first failure."""
    from sqlalchemy import text

    # --- Step 1: connect --------------------------------------------------
    try:
        con = db.get_engine().connect()
    except Exception as exc:
        # Error type only: full messages can contain the host name.
        sys.exit(f"Step 1 FAILED: cannot connect ({type(exc).__name__}). "
                 "Check private/.env and the firewall.")

    with con:
        db_name = con.execute(text("SELECT current_database()")).scalar()
        print(f"Step 1 ok: connected to database '{db_name}'")

        # --- Step 2: permission -------------------------------------------
        # CREATE on the database is needed to create schemas. If all schemas already
        # exist (e.g. created by an admin), the permission is not needed.
        can_create = con.execute(
            text("SELECT has_database_privilege(current_database(), 'CREATE')")).scalar()
        existing = con.execute(
            text("SELECT count(*) FROM pg_namespace WHERE nspname = ANY(:s)"), {"s": SCHEMAS}).scalar()
        if not can_create and existing < len(SCHEMAS):
            sys.exit("Step 2 FAILED: this user cannot create schemas. Ask the database admin to run:\n"
                     f"  GRANT CREATE ON DATABASE {db_name} TO <your_user>;")
        print("Step 2 ok: permission to create schemas" if can_create
              else "Step 2 ok: all schemas already exist")

        # --- Step 3: run SQL files ----------------------------------------
        for sql_file in SQL_FILES:
            try:
                # exec_driver_sql sends the whole file as-is (it holds several statements).
                con.exec_driver_sql(sql_file.read_text(encoding="utf-8"))
                con.commit()
            except Exception as exc:
                con.rollback()  # undo anything this file did, so the database stays as before
                sys.exit(f"Step 3 FAILED running {sql_file.name} ({type(exc).__name__}). "
                         "Nothing changed.")
            print(f"Step 3 ok: ran {sql_file.relative_to(REPO_ROOT).as_posix()}")

        # --- Step 4: verify -----------------------------------------------
        # to_regclass returns NULL when a table does not exist.
        missing = [
            table for table in REQUIRED_TABLES
            if not con.execute(text("SELECT to_regclass(:t) IS NOT NULL"), {"t": table}).scalar()
        ]
        if missing:
            sys.exit(f"Step 4 FAILED: missing {', '.join(missing)}")
        print(f"Step 4 ok: {', '.join(REQUIRED_TABLES)} ready")


if __name__ == "__main__":
    main()
