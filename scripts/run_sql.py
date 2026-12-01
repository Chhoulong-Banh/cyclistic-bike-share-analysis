"""
run_sql.py — Run a .sql file in the database named on its first line.

Phase:        All (used for sql/checks/ files)
Usage:        python scripts/run_sql.py <file.sql>
              python scripts/run_sql.py <file.sql> --allow-write   # only if the file must change data
Inputs:       a .sql file whose line 1 is:  -- database: DB_NAME   (= DB_NAME from private/.env)
                                        or:  -- database: <name>     (pins a specific database)
              private/.env for host, user and password
Outputs:      each query's result printed as a table, in order
Side effects: none by default — the session is READ ONLY, so any INSERT/UPDATE/DELETE/DROP fails.
Requires:     pip install -r requirements.txt

Why: PostgreSQL has no USE statement; a query window cannot switch database. This runner
gives the same effect: the file's own line 1 chooses the database, not an editor default.
'DB_NAME' keeps files portable: each person's .env names their own project database.
Stops at the first error: nothing after it runs, and no results of that run are shown.
"""
import os
import re
import sys
from pathlib import Path

# Make `import db` work when this file is run directly from any folder.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import db  # noqa: E402  (import after the path change above)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
# Line 1 must look like:  -- database: DB_NAME   (or a literal name, e.g. -- database: demo_db)
DATABASE_TAG = re.compile(r"^--\s*database:\s*([A-Za-z0-9_]+)\s*$")
MAX_ROWS_SHOWN = 50   # long results are cut, with a note


def read_target_database(sql_text: str, file_name: str) -> str:
    """Return the database name declared on line 1, or exit with a clear message."""
    first_line = sql_text.splitlines()[0] if sql_text else ""
    match = DATABASE_TAG.match(first_line.strip())
    if not match:
        sys.exit(f"{file_name}: line 1 must be '-- database: <name>' (found: {first_line!r})")
    return match.group(1)


def print_table(columns: list, rows: list) -> None:
    """Print one result as a simple aligned text table."""
    shown = rows[:MAX_ROWS_SHOWN]
    cells = [[("NULL" if v is None else f"{v:,}" if isinstance(v, int) else str(v)) for v in r] for r in shown]
    widths = [max([len(c)] + [len(r[i]) for r in cells]) for i, c in enumerate(columns)]
    print(" | ".join(c.ljust(w) for c, w in zip(columns, widths)))
    print("-+-".join("-" * w for w in widths))
    for r in cells:
        print(" | ".join(v.ljust(w) for v, w in zip(r, widths)))
    note = f", showing first {MAX_ROWS_SHOWN}" if len(rows) > MAX_ROWS_SHOWN else ""
    print(f"({len(rows)} row{'s' if len(rows) != 1 else ''}{note})\n")


def main() -> None:
    """Read the file, connect to its declared database, run it, print every result."""
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    allow_write = "--allow-write" in sys.argv
    if len(args) != 1:
        sys.exit(__doc__)
    path = Path(args[0])
    sql_text = path.read_text(encoding="utf-8")

    # --- The file chooses the database (like USE) ------------------------------
    target = read_target_database(sql_text, path.name)
    if target != "DB_NAME":
        # A literal name pins the database: set before db.py loads .env, so it wins there.
        os.environ["DB_NAME"] = target
    else:
        db.load_env()  # use the project database from private/.env
        target = os.environ.get("DB_NAME") or sys.exit("DB_NAME is not set in private/.env")
    print(f"File: {path.as_posix()}  ->  database: {target}  "
          f"({'read-write' if allow_write else 'read-only'})\n")

    raw_con = db.get_engine().raw_connection()
    try:
        # Read-only session by default: the database refuses any change.
        raw_con.driver_connection.read_only = not allow_write
        with raw_con.cursor() as cur:
            # The whole file is sent at once; PostgreSQL runs the statements in order
            # and stops at the first error. Each SELECT's result is read with nextset().
            cur.execute(sql_text)
            while True:
                if cur.description:  # this statement returned rows
                    print_table([d.name for d in cur.description], cur.fetchall())
                if not cur.nextset():
                    break
        if allow_write:
            raw_con.commit()
        else:
            raw_con.rollback()  # nothing to keep in read-only mode
    except Exception as exc:
        raw_con.rollback()
        # The SQL error text (e.g. the guard's message) is safe to show; connection errors are not.
        message = str(exc).splitlines()[0] if hasattr(exc, "sqlstate") else type(exc).__name__
        # When one statement fails, PostgreSQL abandons the whole batch, so results of
        # statements before the error are not shown either — re-run after fixing the cause.
        sys.exit(f"STOPPED: {message}\nThe file stopped at this error: nothing after it ran, "
                 "and no results are shown. Nothing was changed.")
    finally:
        raw_con.close()


if __name__ == "__main__":
    main()
