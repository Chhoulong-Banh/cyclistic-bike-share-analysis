# Coding Standards

Every script and SQL file in this repo follows these rules, so a reader can understand
what it does, why, and how to run it without asking.

## File header (required)
Python — module docstring at the top:
```
<file name> — <one-line purpose>

Phase:        Ask / Prepare / Process / Analyse / Share / Act
Usage:        <exact command>
Inputs:       <files, settings, tables read>
Outputs:      <files, tables, messages produced>
Side effects: <what it changes; "none" if read-only>
Requires:     <setup steps that must run first>
```
SQL — the same fields in a `/* ... */` block, plus **Run order** and **Re-run safe**.
Check queries (`sql/checks/`) also state **Expected** and **Result recorded in: <doc §> on <date>**.

## Evidence rule
Every number recorded in the docs must come from a saved query or script — never from a query that exists only in a chat. Ad-hoc queries that produce recorded evidence go into `sql/checks/`.

## Inside the code
| Rule | Example |
|---|---|
| Section dividers for each part | `# ---- Constants ----`, `-- ---- raw.trips ----` |
| A comment on each step, saying **why** more than what | `# error type only: full messages can contain the host name` |
| Docstring on every function: purpose, Args, Returns, Raises | see `scripts/db.py` |
| Type hints on function arguments | `def load_file(csv_path: str) -> None:` |
| Constants in UPPER_CASE at the top, no values buried in code | `EXPECTED_HEADER = [...]` |
| User-facing errors say what to do next | `Run first: python scripts/00_setup_db.py` |
| Never print secrets or full connection errors | print `type(exc).__name__` only |

## Style
- Python: PEP 8, lines ≤ 100 characters, `snake_case` names.
- SQL: UPPERCASE keywords, one column per line in `CREATE TABLE`, a comment per column group.
- File names numbered in run order: `00_`, `01_`, `02_` …

## Before committing
- **Every new file or folder is added to the [Repository map](../README.md#repository-map)** with a one-line purpose, in the same change.
- Behaviour re-tested after any rewrite (same output as before).
- Secret scan run (`private/` and `.env` never staged).
