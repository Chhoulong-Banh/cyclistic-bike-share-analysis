"""
db.py — Shared database connection for all project scripts.

Phase:        All phases (imported by other scripts; can also be run as a test)
Usage:        python scripts/db.py            # connection test
              from db import get_engine       # inside another script
Inputs:       DB_* settings from environment variables, private/.env or .env
Outputs:      a SQLAlchemy engine (in code) / one status line (when run as a test)
Side effects: none — reads settings, opens and closes a connection
Requires:     pip install -r requirements.txt; private/.env (see .env.example)

Why generic DB_* names: the same names work in .env and as environment variables, and for
other databases (set DB_DIALECT). Note: the project's SQL is written for PostgreSQL.

DB_TIMEZONE (optional, e.g. Australia/Melbourne): every connection shows AUDIT times
(loaded_at, logged_at, built_at) in this zone. Trip times are stored without a zone
(Chicago local) and are never shifted by this setting.
"""
import os
from pathlib import Path

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
# Settings that must have a value before we try to connect.
REQUIRED_SETTINGS = ["DB_DIALECT", "DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD"]

# Repo root = the folder above scripts/. Used so the script works from any working folder.
REPO_ROOT = Path(__file__).resolve().parent.parent

# Where settings files are looked for, in order. The first value found for a name wins.
ENV_FILES = [REPO_ROOT / "private" / ".env", REPO_ROOT / ".env"]

# Public template listing every setting name (no values). Used to warn about missing settings.
ENV_TEMPLATE = REPO_ROOT / ".env.example"


# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------
def parse_env_value(raw_value: str) -> str:
    """Turn the text after '=' in a .env line into the real value.

    Args:
        raw_value: text after the '=' sign, e.g. 'demo_db', '"p@ss#1"', '5432  # port'.

    Returns:
        The value without surrounding quotes or a trailing comment.
    """
    value = raw_value.strip()
    # Quoted value: keep everything inside the quotes, including '#'.
    # (A password may contain '#', which would otherwise look like a comment.)
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    # Unquoted value: drop a trailing ' # comment' if there is one.
    return value.split(" #", 1)[0].strip()


def setting_names(path: Path) -> set:
    """Return the setting NAMES in a .env-style file (values are never read)."""
    names = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            names.add(line.split("=", 1)[0].strip())
    return names


def warn_missing_settings() -> None:
    """Warn if the template has settings that the local settings file does not.

    Why: private/.env is never edited by scripts (it holds the password), so a new
    setting added to .env.example after a `git pull` would otherwise be missed silently.
    Warning only — required settings are enforced separately in get_engine().
    """
    local = next((p for p in ENV_FILES if p.exists()), None)
    if local is None or not ENV_TEMPLATE.exists():
        return
    missing = sorted(setting_names(ENV_TEMPLATE) - setting_names(local))
    if missing:
        print(f"Note: {local.relative_to(REPO_ROOT).as_posix()} is missing settings listed in "
              f".env.example: {', '.join(missing)}\n"
              "      Copy them from .env.example (see docs/SETUP.md step 3).")


def load_env() -> None:
    """Read KEY=VALUE lines from the .env files into os.environ.

    Values already set (for example as environment variables) are never overwritten,
    so the environment always takes priority over files.
    """
    for path in ENV_FILES:
        if not path.exists():
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            # Skip blank lines, full-line comments and lines without '='.
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, raw_value = line.split("=", 1)
            os.environ.setdefault(key.strip(), parse_env_value(raw_value))


# ---------------------------------------------------------------------------
# Connection
# ---------------------------------------------------------------------------
def get_engine():
    """Create a SQLAlchemy engine from the DB_* settings.

    Returns:
        sqlalchemy.engine.Engine ready to open connections.

    Raises:
        RuntimeError: if any required setting is missing.
    """
    # Imported here so `import db` works even before packages are installed
    # (the error then appears only when a connection is actually needed).
    from sqlalchemy import create_engine
    from sqlalchemy.engine import URL

    load_env()
    warn_missing_settings()

    # Stop early with a clear message instead of a confusing driver error.
    missing = [name for name in REQUIRED_SETTINGS if not os.environ.get(name)]
    if missing:
        raise RuntimeError(f"Missing settings: {', '.join(missing)} — see .env.example")

    # sslmode is a PostgreSQL option (Azure requires 'require'); other databases leave it blank.
    query = {"sslmode": os.environ["DB_SSLMODE"]} if os.environ.get("DB_SSLMODE") else {}

    # URL.create builds the connection address safely: special characters in the
    # password (@ : /) are escaped, unlike building the string by hand.
    url = URL.create(
        drivername=os.environ["DB_DIALECT"],
        host=os.environ["DB_HOST"],
        port=int(os.environ["DB_PORT"]),
        database=os.environ["DB_NAME"],
        username=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        query=query,
    )
    # pool_pre_ping: test a connection before using it, so a dropped connection is replaced.
    engine = create_engine(url, pool_pre_ping=True)

    # Display time zone for audit timestamps, applied to every new connection.
    timezone = os.environ.get("DB_TIMEZONE")
    if timezone:
        from sqlalchemy import event

        @event.listens_for(engine, "connect")
        def set_timezone(dbapi_con, _record):
            # Runs once per new connection. An invalid zone name fails here, early and clearly.
            with dbapi_con.cursor() as cur:
                cur.execute("SELECT set_config('TimeZone', %s, false)", (timezone,))
            dbapi_con.commit()

    return engine


# ---------------------------------------------------------------------------
# Connection test (python scripts/db.py)
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    try:
        from sqlalchemy import text

        with get_engine().connect() as con:
            # version() returns e.g. "PostgreSQL 18.6 on x86_64-pc-linux-gnu, compiled by ..."
            version = con.execute(text("SELECT version()")).scalar().split(",")[0]
            zone = con.execute(text("SHOW TimeZone")).scalar()
            print(f"Connected. {version} · display time zone: {zone}")
    except Exception as exc:
        # Print the error TYPE only: full error messages can contain the host name.
        print(f"Connection failed: {type(exc).__name__}. "
              "Check private/.env values and the database firewall.")
