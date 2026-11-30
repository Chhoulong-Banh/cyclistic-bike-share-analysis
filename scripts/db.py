"""
db.py — Shared database connection for all project scripts.

Phase:        All phases (imported by other scripts; can also be run as a test)
Usage:        python scripts/db.py            # connection test
              from db import get_engine       # inside another script
Inputs:       DB_* settings from environment variables, private/.env or .env
Outputs:      a SQLAlchemy engine (in code) / one status line (when run as a test)
Side effects: none — reads settings, opens and closes a connection
Requires:     pip install -r requirements.txt; private/.env (see .env.example)

Why generic DB_* names: the same names work in .env and in Colab Secrets, and for
other databases (set DB_DIALECT). Note: the project's SQL is written for PostgreSQL.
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


def load_env() -> None:
    """Read KEY=VALUE lines from the .env files into os.environ.

    Values already set (for example by Colab Secrets) are never overwritten,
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
    return create_engine(url, pool_pre_ping=True)


# ---------------------------------------------------------------------------
# Connection test (python scripts/db.py)
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    try:
        from sqlalchemy import text

        with get_engine().connect() as con:
            # version() returns e.g. "PostgreSQL 18.6 on x86_64-pc-linux-gnu, compiled by ..."
            version = con.execute(text("SELECT version()")).scalar().split(",")[0]
            print(f"Connected. {version}")
    except Exception as exc:
        # Print the error TYPE only: full error messages can contain the host name.
        print(f"Connection failed: {type(exc).__name__}. "
              "Check private/.env values and the database firewall.")
