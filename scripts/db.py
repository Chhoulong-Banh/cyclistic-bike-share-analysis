"""Database connection — settings come from environment variables only.

Where values come from (first found wins):
  1. Already-set environment variables (e.g. Colab Secrets loaded by the notebook)
  2. private/.env   (local, git-ignored)
  3. .env           (repo root, git-ignored)
No secrets in this file. Names are generic (DB_*) so other databases can be used.
Note: the project's SQL is written for PostgreSQL; other databases need SQL changes.

Test:  python scripts/db.py
"""
import os
from pathlib import Path

REQUIRED = ["DB_DIALECT", "DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD"]
REPO = Path(__file__).resolve().parent.parent
ENV_FILES = [REPO / "private" / ".env", REPO / ".env"]


def load_env():
    """Load KEY=VALUE lines into os.environ without overwriting values already set."""
    for path in ENV_FILES:
        if path.exists():
            for line in path.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = (x.strip() for x in line.split("=", 1))
                if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
                    v = v[1:-1]                      # quoted value: keep everything inside, incl. #
                else:
                    v = v.split(" #", 1)[0].strip()  # unquoted: drop trailing " # comment"
                os.environ.setdefault(k, v)


def get_engine():
    """Return a SQLAlchemy engine. URL.create handles special characters in passwords."""
    from sqlalchemy import create_engine
    from sqlalchemy.engine import URL
    load_env()
    missing = [k for k in REQUIRED if not os.environ.get(k)]
    if missing:
        raise RuntimeError(f"Missing settings: {', '.join(missing)} — see .env.example")
    query = {"sslmode": os.environ["DB_SSLMODE"]} if os.environ.get("DB_SSLMODE") else {}
    url = URL.create(
        drivername=os.environ["DB_DIALECT"], host=os.environ["DB_HOST"], port=int(os.environ["DB_PORT"]),
        database=os.environ["DB_NAME"], username=os.environ["DB_USER"], password=os.environ["DB_PASSWORD"],
        query=query,
    )
    return create_engine(url, pool_pre_ping=True)


if __name__ == "__main__":
    try:
        from sqlalchemy import text
        with get_engine().connect() as con:
            ver = con.execute(text("SELECT version()")).scalar().split(",")[0]
            print(f"Connected. {ver}")
    except Exception as exc:
        # Print the error type only: full messages can contain the host name.
        print(f"Connection failed: {type(exc).__name__}. Check private/.env values and the database firewall.")
