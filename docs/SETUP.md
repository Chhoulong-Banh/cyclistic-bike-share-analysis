# Setup Guide

How to set up this project on a new machine and run each step. Follow in order.
Tested on **Windows** + VS Code. macOS commands are given where they differ but are **not yet tested**.
Commands run in the VS Code terminal from the **repo root**.

## Windows vs macOS — the only differences
| Task | Windows (PowerShell) | macOS / Linux (Terminal) |
|---|---|---|
| Run Python | `python` | `python3` |
| Activate virtual env | `.venv\Scripts\activate` | `source .venv/bin/activate` |
| Copy a file | `copy a b` | `cp a b` |
| Add `private/` to git exclude | `Add-Content .git\info\exclude "private/"` | `echo private/ >> .git/info/exclude` |
| Path separator | `docs\raw_checks_results.md` | `docs/raw_checks_results.md` |
| Example data folder | `"D:\Data\divvy"` | `"$HOME/Data/divvy"` |

Everything else (git, pip, the scripts) is the same. Where a step differs, it shows **🪟 Windows** and **🍎 macOS / Linux** blocks — use only the one for your OS. Steps with one block are the same on both.

## 0. Prerequisites
| Need | Check |
|---|---|
| Python 3.10+ | `python --version` |
| Git | `git --version` |
| VS Code (+ PostgreSQL extension, optional) | — |
| A PostgreSQL **server** you can reach (this project: Azure Database for PostgreSQL, Flexible Server) | — |
| An empty **database** on it, and a user allowed to create schemas in it | see step 4 |

## 1. Get the code
```
git clone <repo-url>
cd cyclistic-bike-share-analysis
```

## 2. Create a virtual environment and install packages
**🪟 Windows (PowerShell)**
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```
**🍎 macOS / Linux**
```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
`requirements.txt` lists each package and which script uses it. Your prompt shows `(.venv)` when the environment is active.

## 3. Private folder and credentials
**🪟 Windows (PowerShell)**
```
mkdir private
Add-Content .git\info\exclude "private/"
copy .env.example private\.env
```
> Don't use `echo ... >>` in PowerShell for the exclude file — it can write a format git cannot read.

**🍎 macOS / Linux**
```
mkdir private
echo private/ >> .git/info/exclude
cp .env.example private/.env
```
**Both:** check it worked — this must print a rule:
```
git check-ignore -v private/.env
```
Open `private/.env` and fill in your values.
- No quotes needed, except a password containing `#`, spaces or quotes → wrap it in double quotes.
- `DB_TIMEZONE` (e.g. `Australia/Melbourne`) sets how **audit times** (`loaded_at`, `logged_at`) are shown. Trip times are Chicago local time and are never shifted.
- `private/` is excluded from git; `.env` is git-ignored. Never commit either.
- **When `.env.example` changes** (e.g. after `git pull`), copy any new settings into `private/.env`. Scripts print a `Note: ... missing settings` line if you forget.

## 4. Test the database connection
**🪟 Windows**
```
python scripts\db.py
```
**🍎 macOS / Linux**
```
python3 scripts/db.py
```
Expected: `Connected. PostgreSQL <version> ... · display time zone: <your DB_TIMEZONE>`
If it fails: it prints the error type only. Check `private/.env` values and that your current IP is allowed in the database firewall.

### 4b. If you have no database yet
On a new server only the admin database (`postgres`) exists. Connect to it once (VS Code extension → server → `postgres` → **New Query**) and run:
```sql
CREATE DATABASE cyclistic;   -- any name; then set DB_NAME=cyclistic in private/.env
```
If you are not the server admin, ask the admin to create it and run `GRANT CREATE ON DATABASE cyclistic TO <your_user>;`. Then repeat step 4.

### 4c. Create the project tables
**🪟 Windows**
```
python scripts\00_setup_db.py
```
**🍎 macOS / Linux**
```
python3 scripts/00_setup_db.py
```
Expected:
```
Step 1 ok: connected to database '<name>'
Step 2 ok: permission to create schemas
Step 3 ok: ran sql/00_schemas.sql
Step 3 ok: ran sql/01_load.sql
Step 3 ok: ran sql/02_ref_station_map.sql
Step 4 ok: raw.trips, raw.load_log, ref.station_map ready
```
Safe to run again: schemas and tables are created only if missing; station decisions are inserted or updated (never duplicated); other schemas are never touched. If a step fails it stops and says what to do.
> On a database where `raw.trips` is already loaded, the first re-run builds the duplicate-guard index — allow a few minutes.

## 5. Get the data
Raw data is **not** included (licence). Download the monthly files from the [official Divvy source](https://divvy-tripdata.s3.amazonaws.com/index.html):
the 24 monthly files for **January 2024 – December 2025**. Unzip all CSVs into one folder **outside the repo**; each is named `YYYYMM-divvy-tripdata.csv` (e.g. `202512-divvy-tripdata.csv`).

## 6. Run raw checks (Prepare, R1–R10)
Read-only on the CSVs. Replace `<data_dir>` with your data folder and `<work_dir>` with any scratch folder outside the repo.

**🪟 Windows**
```
python scripts\01_raw_checks.py load  "<data_dir>" "<work_dir>\raw.duckdb"
python scripts\01_raw_checks.py check "<data_dir>" "<work_dir>\raw.duckdb" docs\raw_checks_results.md
```
**🍎 macOS / Linux**
```
python3 scripts/01_raw_checks.py load  "<data_dir>" "<work_dir>/raw.duckdb"
python3 scripts/01_raw_checks.py check "<data_dir>" "<work_dir>/raw.duckdb" docs/raw_checks_results.md
```
Compare your results with `docs/raw_checks_results.md` (total 11,413,562 rows).

## 7. Load raw data to the database (Prepare)
**7a.** Tables must exist first: step 4c (`scripts/00_setup_db.py`). The loader checks this and stops with a message if they are missing.

**7b. Load one file per run.** Start with the smallest month to test:

**🪟 Windows**
```
python scripts\02_load_raw.py "<data_dir>\202512-divvy-tripdata.csv"
```
**🍎 macOS / Linux**
```
python3 scripts/02_load_raw.py "<data_dir>/202512-divvy-tripdata.csv"
```
Expected: `202512-divvy-tripdata.csv: 140,534 rows in CSV · 140,534 loaded · matches CSV ✅ · <n> s`

- **All-or-nothing per file:** if it fails, nothing from that file is kept. Fix and re-run the same command.
- **Re-running a file is safe:** its old rows are replaced, never duplicated.
- **Duplicates are blocked three ways:** only official names `YYYYMM-divvy-tripdata.csv` are accepted (a renamed copy is refused); a re-run replaces the file's rows; the database refuses the same trip from the same file twice (unique index), even from a manual `INSERT`.
- Every attempt is logged in `raw.load_log`.

**7c. Optional — all files in one go** (calls the same script once per file; stop and check if any line says FAILED):

**🪟 Windows (PowerShell)**
```
Get-ChildItem "<data_dir>\*-divvy-tripdata.csv" | ForEach-Object { python scripts\02_load_raw.py $_.FullName }
```
**🍎 macOS / Linux**
```
for f in "<data_dir>"/*-divvy-tripdata.csv; do python3 scripts/02_load_raw.py "$f"; done
```

**7d. Check the load** (New Query):
```sql
SELECT src_file, csv_rows, rows_loaded, status, logged_at
FROM raw.load_log ORDER BY logged_at DESC;
SELECT count(*) FROM raw.trips;   -- expected after all 24 files: 11,413,562 (R1)
```

## 8. Build the clean tables (Process)
Applies cleaning rules C1–C8 (see `sql/03_clean.sql` header) in one transaction. Took ~14 min (820 s) on Azure B1ms for 11.4M rows — avoid unnecessary re-runs.

**🪟 Windows**
```
python scripts\03_clean.py
```
**🍎 macOS / Linux**
```
python3 scripts/03_clean.py
```
Expected output (actual run, 2026-11-30):
```
Step                                      rows      casual      member
raw.trips                           11,413,562
− C1 e-scooter                         144,337      85,215      59,122
− C2 duplicate ride_id                     211         132          79
− C3 length outside 1 min - 24 h       285,316     151,393     133,923
− C8 operational station                   134          14         120
  KEPT (clean.trips)                10,983,564   3,914,401   7,069,163

Reconciliation ✅  raw 11,413,562 = removed + kept
Coordinates present but not numeric (set to NULL): 0
Stations to review: none
```
Your numbers should match exactly if you use the same 24 source files (see `docs/data_notes.md` §9).
- Re-running is safe: the clean tables are rebuilt; `raw.trips` is never changed.
- If the build fails, nothing changes (previous clean tables stay as they were).
- Use `clean.trips` for analysis. Excluded rows stay in `clean.trips_all` with their reason.
- **Stations to REVIEW:** names that look operational but have no decision yet. Nothing is excluded automatically — add a row to `sql/02_ref_station_map.sql`, re-run step 4c, then this step.

## 9. Run a check query (any time)
Check files in `sql/checks/` are read-only and declare their database on line 1: `-- database: DB_NAME` means *your project database*, taken from `private/.env` (this project: `demo_db`).
PostgreSQL has no `USE` statement, so a file cannot switch database by itself. **Use one of two ways:**

| Way | Steps | Database used |
|---|---|---|
| **A. Terminal** (recommended for evidence) | Run the command below | From the file's line 1 (`DB_NAME` in your `.env`) — automatically |
| **B. VS Code extension** | Right-click **your project database** (e.g. `demo_db`) → **New Query** → paste the **whole** file → Run | The one you right-clicked |

**A — 🪟 Windows**
```
python scripts\run_sql.py sql\checks\01_load_reconciliation.sql
```
**A — 🍎 macOS / Linux**
```
python3 scripts/run_sql.py sql/checks/01_load_reconciliation.sql
```
- **B — don't** open the `.sql` file from the file explorer and press Run: it then connects to the extension's default database (often `postgres`), and the file's guard stops with `No project tables in database ...`.
- `private/.env` is read by the Python scripts only — VS Code's PostgreSQL extension does not use it.
- Each file lists its expected result and an actual example in its comments.

## 10. Level 1 analysis (Analyse)
Builds two small summary tables from `clean.trips` (`clean.l1_trip_counts`, `clean.l1_ride_length`), checks them, then prints metrics M1–M6 and the H3 verdict for 2025. One transaction: if a check fails, the file stops and the previous summary tables stay as they were. Expect several minutes on Azure B1ms (it reads ~11M rows three times).

`--allow-write` is required because the file rebuilds the two tables (without it the database refuses the change).

**🪟 Windows**
```
python scripts\run_sql.py sql\04_analyse_l1.sql --allow-write
```
**🍎 macOS / Linux**
```
python3 scripts/run_sql.py sql/04_analyse_l1.sql --allow-write
```
Expected output: no `STOPPED:` line, then 7 result tables (M1 trips · M2 ride length · M3 day of week · M4 month · M5 start hour · M6 bike type + stations · H3 verdict). Your numbers should match `docs/analysis_results.md` §1 exactly if you use the same 24 source files.
- `STOPPED: Check 3a…3d failed` means the summary does not match `clean.trips` — do not use the numbers; the message says which check and by how much.
- Re-running is safe: only the two `l1_` tables are rebuilt; `clean.trips` is never changed.

## 11. Export Level 1 for Tableau (Share)
Tableau Public reads files, not databases. This writes the two Level 1 summary tables to `exports/` as CSV. Read-only in the database; it refuses to export if the summary no longer matches `clean.trips`, and a failed run leaves the old files unchanged.

**🪟 Windows**
```
python scripts\04_export_l1.py
```
**🍎 macOS / Linux**
```
python3 scripts/04_export_l1.py
```
Expected output (actual run, 2026-12-01):
```
exports/l1_trip_counts.csv: 40,394 rows, 10,983,564 trips (= clean.trips ✅)
exports/l1_ride_length.csv: 28 rows, 'all' slices = 10,983,564 trips ✅
```
- In Tableau Public: **Connect → Text file** → `exports/l1_trip_counts.csv`; add `l1_ride_length.csv` as a second data source for medians.
- First time in Tableau? Click-by-click steps with a check value per sheet: [`docs/tableau_build_guide.md`](tableau_build_guide.md).
- Shares must be computed from `trip_count` (e.g. `SUM([trip_count])` as % of total per rider type), never typed in. Check: 2025 casual weekend share = 37.2% (`docs/analysis_results.md` §1.1).
- Re-run after any re-run of step 10. Unchanged data gives identical files.

## 12. Level 2 analysis (Analyse)
Builds the station, corridor and segment tables from `clean.trips`, checks them (4a–4g), then prints the H1 and H2 verdicts, segments S1–S4, the unique total, the station and corridor lists and the 2024 stability table. One transaction: if a check fails, the file stops and the previous tables stay as they were. Roughly 10–20 min on Azure B1ms. Same style as step 10.

**🪟 Windows**
```
python scripts\run_sql.py sql\05_analyse_l2.sql --allow-write
```
**🍎 macOS / Linux**
```
python3 scripts/run_sql.py sql/05_analyse_l2.sql --allow-write
```
Expected output: no `STOPPED:` line, then 8 result tables, L2-1 … L2-8. Your numbers should match `docs/analysis_results.md` §2–§3 exactly if you use the same 24 source files.
- `STOPPED: Check 4… failed` means a summary does not match the data — do not use the numbers; the message says which check and by how much.
- Re-running is safe: only the three `l2_` tables are rebuilt; `clean.trips` is never changed. Re-run only if `clean.trips` is rebuilt or a Level 2 definition changes (Decision Log).

## 13. Export Level 2 for Tableau (Share)
Writes the three Level 2 summary tables, plus two ready-to-chart files (segment sizes, scorecard), to `exports/` as CSV. Read-only in the database; refuses to export if the tables no longer match `clean.trips`; a failed run leaves the old files unchanged.

**🪟 Windows**
```
python scripts\05_export_l2.py
```
**🍎 macOS / Linux**
```
python3 scripts/05_export_l2.py
```
Expected output (actual run, 2026-12-02):
```
exports/l2_segment_counts.csv: 84 rows, 10,983,564 trips (= clean.trips ✅)
exports/l2_station_stats.csv: 3,708 rows (stations per year, 50 flagged top-50 each ✅)
exports/l2_member_corridors.csv: 244 rows (member corridors only) ✅
exports/l2_segment_sizes.csv: 32 rows (8 segments per year × rider type) ✅
exports/l2_scorecard.csv: 12 rows (6 verdicts per year) ✅
```
- Re-run after any re-run of step 12. Unchanged data gives identical files.
- In Tableau Public: **Data → New Data Source → Text file** → `l2_segment_sizes.csv`, `l2_station_stats.csv`, `l2_scorecard.csv` ([guide](tableau_build_guide.md) Part I). `l2_segment_counts.csv` and `l2_member_corridors.csv` are for checks and Level 3; they aren't charted.

## 14. Level 3 pieces and tourist share (Analyse)
Splits every clean trip into exactly one piece (Core, Station-only, Route-only, Time-only, None), flags trips touching that year's top-10 casual stations, and checks the pieces against the Level 2 table (3a–3d). One transaction: if a check fails, nothing is kept. Roughly 3–6 min on Azure B1ms.

**🪟 Windows**
```
python scripts\run_sql.py sql\06_analyse_l3.sql --allow-write
```
**🍎 macOS / Linux**
```
python3 scripts/run_sql.py sql/06_analyse_l3.sql --allow-write
```
Expected output: no `STOPPED:` line, then 3 result tables, L3-1 … L3-3. In L3-1, Core must equal S4 from step 12. Actual run, 2026-12-03 (casual trips):
```
2025: Core 82,512 (4.3%) · Station-only 147,530 (7.7%) · Route-only 7,788 (0.4%) · Time-only 403,579 (21.1%) · None 1,274,347 (66.5%)
2024: Core 78,326 (3.9%) · Station-only 139,124 (7.0%) · Route-only 15,979 (0.8%) · Time-only 419,167 (21.0%) · None 1,346,049 (67.3%)
2025 tourist share among trips with a station: all casual 18.1% · Core 3.0% · Station-only 6.2% · Route-only 3.6% · Time-only 15.6%
```

## 15. Level 3 scoring (Recommend)
Exports the Level 3 tables and applies criterion v2 (MASTER_PLAN §8). Read-only in the database; if any check fails, no file is written.

**🪟 Windows**
```
python scripts\06_score_l3.py
```
**🍎 macOS / Linux**
```
python3 scripts/06_score_l3.py
```
Expected output: one line per piece, then one line for the H2-station campaign reach; `exports/l3_piece_counts.csv`, `l3_tourist_stations.csv`, `l3_scoring.csv`, `l3_station_reach.csv` written. Actual run, 2026-12-03 (reach line added 2026-12-04):
```
Core          4.3%  gate PASS  stability High  channel High    3%: rank 1   5%: below floor
Station-only  7.7%  gate PASS  stability High  channel High    3%: rank 1   5%: rank 1
Route-only    0.4%  gate PASS  stability Low   channel Medium  3%: below    5%: below floor
Time-only    21.1%  gate PASS  stability High  channel Medium  3%: rank 3   5%: rank 2
Station reach (re-run 2026-12-04): S2 226,128 (11.8%) = Station-only 147,530 + Core at stations 78,598; Core on corridors only 3,914 (0.2%)
```

## 16. Level 3 chart for the final report (Act)
Draws `docs/img/l3_targets.svg` from the two Level 3 exports. No database and no extra packages. It stops without writing if the rank order, channel values or counts no longer match the chart's design (MASTER_PLAN §8, 2026-12-04).

**🪟 Windows**
```
python scripts\07_chart_l3.py
```
**🍎 macOS / Linux**
```
python3 scripts/07_chart_l3.py
```
Expected output: `docs/img/l3_targets.svg written`. Re-run after any re-run of step 15.

## 17. Editable PowerPoint version of the chart (Act, optional)
Writes `docs/img/l3_targets_editable.pptx`: one slide with a native PowerPoint chart you can change yourself (right-click the chart → **Edit Data**; click a bar to recolour it; every text box is editable). Needs `python-pptx` (in `requirements.txt`). Same checks as step 16. The 3% / 5% floors are written as text, not drawn lines, so they stay correct after editing.

**🪟 Windows**
```
python scripts\08_chart_l3_pptx.py
```
**🍎 macOS / Linux**
```
python3 scripts/08_chart_l3_pptx.py
```
Expected output: `docs/img/l3_targets_editable.pptx written`. Re-running overwrites any manual edits — save your edited copy under another name.

## Troubleshooting
| Symptom | Fix |
|---|---|
| `ModuleNotFoundError` | Virtual environment not active → step 2 |
| `python` not found (macOS) | Use `python3` |
| PowerShell blocks `activate` ("running scripts is disabled") | Run once: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| `Missing settings: ...` | A `DB_*` value is blank in `private/.env` |
| `Connection failed: OperationalError` | Wrong host/user/password, or IP not in firewall |
| `Not set up yet: raw.trips / raw.load_log missing` | Run step 4c |
| `Step 2 FAILED: this user cannot create schemas` | Ask the admin for `GRANT CREATE ON DATABASE ...` (step 4b) |
| `database "<name>" does not exist` | Step 4b, or fix `DB_NAME` |
| `RECONCILIATION FAILED` | Do not use the clean tables; share the printed table for review |
| `refused — name must be YYYYMM-divvy-tripdata.csv` | Use the original file name; don't load renamed copies |
| `duplicate key value violates unique constraint` | That trip is already loaded from that file — use the loader, which replaces a file's rows |
