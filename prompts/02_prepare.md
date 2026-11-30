# 02 — Prepare: Prompt Templates

> Generalised from the Prepare phase; no transcripts. Each template lists what to check in the AI's answer.

## 1. Design raw-data checks before cleaning
**Phase / task:** Prepare — decide what to check on the raw files before changing anything.
**Used for:** [`scripts/01_raw_checks.py`](../scripts/01_raw_checks.py) → [`docs/raw_checks_results.md`](../docs/raw_checks_results.md) · [ai_log](../ai_log.md) row 7

**Prompt template**
```
I have <n> raw files of <dataset>: <grain, e.g. one row = one trip>, columns <list>.
Before any cleaning, list the checks I should run on the raw data, read-only.
For each check: what it detects, why it matters for <my question>, and the query logic.
Cover at least: row counts per file, column names/order, key nulls and duplicates
(within and across files), value parsing, category values, ranges, time-zone/DST effects,
missing location fields, ID↔name consistency, and file boundary effects.
Do not suggest fixes yet — only what to measure.
```
**What to check in the output:** every check is read-only; results are counts I can reproduce; each check links to a decision later (keep / exclude / limitation). Re-run any surprising number with a second, independent query.

## 2. Stress-test a data load design
**Phase / task:** Prepare — make the load safe before running it on real data.
**Used for:** [`scripts/02_load_raw.py`](../scripts/02_load_raw.py), [`sql/01_load.sql`](../sql/01_load.sql) · [ai_log](../ai_log.md) row 8

**Prompt template**
```
Plan: load <n> files (<size>) from <source> into <database / tier> using <method>.
Stress-test it. What happens if:
- the connection drops mid-file
- the script crashes or the machine sleeps
- a file is too large, or the session times out
- the same file is loaded twice
- the database runs low on storage or CPU
For each: what the design does, what data could be lost or duplicated, and how I would know.
Then suggest the SIMPLEST design that still guarantees: all-or-nothing per file,
safe re-runs, and a log that reconciles to my source row counts.
```
**What to check:** the simplest version wins — remove anything (retries, chunking) that a real failure has not required; every failure mode ends in a logged, recoverable state.

## 3. Review setup from scratch
**Phase / task:** Prepare — catch "works on my machine" assumptions.
**Used for:** [`scripts/00_setup_db.py`](../scripts/00_setup_db.py), [`docs/SETUP.md`](../docs/SETUP.md) steps 4b–4c · [ai_log](../ai_log.md) row 10

**Prompt template**
```
Assume a new machine and an EMPTY database server. A reader follows only <setup guide>.
Here are the scripts: <list>.
1. List every thing the setup assumes already exists (database, schema, tables,
   permissions, packages, folders, settings).
2. For each, what error the reader would see, and whether it is clear what to do next.
3. Propose the smallest change so each failure stops early with a plain message.
Then list the tests that would prove it: wrong order, missing permission, run twice.
```
**What to check:** test it on a genuinely empty database, not your own setup; every failure message says what to do next and never prints secrets.
