# Cyclistic Bike-Share: From Usage Patterns to Conversion Targets | AI-Augmented Workflow

**Where and when do casual riders already ride like members — so marketing knows where to focus first?**

## The Answer
_To be filled with verified numbers on completion (see plan, Section 1)._

> **Plan:** [`docs/MASTER_PLAN.md`](docs/MASTER_PLAN.md) is the source of truth.
> **Data:** Divvy trips Jan–Dec 2025 (primary), Jan–Dec 2024 (stability check only).
>
> **Dashboard:** [Tableau Public — Cyclistic: Casual riders vs members](https://public.tableau.com/app/profile/chhoulong.banh/viz/CyclisticCasualridersvsmembers/1_Howtheyride) (page 1 *How they ride*, page 2 *When and where*)
>
> Status: 🚧 Ask ✅ · Prepare ✅ (11,413,562 raw rows loaded and reconciled to source) · Process ✅ (10,983,564 clean trips; every exclusion counted) · Analyse Level 1 ✅ + dashboard page 1 ✅ — **Publish milestone 1** · Analyse Level 2 ✅ + dashboard page 2 ✅ — **Publish milestone 2** · Level 3 (Recommend) in progress — segments scored ([results §4](docs/analysis_results.md#4-level-3--which-segments-are-the-strongest-conversion-targets-2025)) and test proposed ([§5](docs/analysis_results.md#5-level-3--how-moreno-could-test-it-a)). The original guided-capstone work is preserved on branch `archive/v1-guided-junior`.

## Role
**Data Analyst, Cyclistic marketing analytics team.** Reports to Lily Moreno (Director of Marketing).
- **I own:** the analysis, its rigour and limitations, and a recommendation to Moreno.
- **Moreno owns:** the marketing strategy and which recommendation goes forward.
- **Executive team owns:** final approval.

## The challenge
Moreno's goal: convert casual riders into annual members. My question: how do members and casuals ride differently, and which differences are the strongest conversion targets? One dataset, three levels:

| Level | Question | Evidence |
|---|---|---|
| 1. Describe | How do casual riders and annual members ride differently? | Clean, reconciled pipeline; correct descriptive analysis |
| 2. Segment | Which casual trips already look like member trips, and what share are they? | Rule-based segmentation; size as share of casual trips (not riders) |
| 3. Recommend | Which segments are the strongest conversion targets for Moreno, and how could she test them? | Non-overlapping segments scored on size and reachability, shown separately; test design, data Cyclistic needs to measure conversion |

## AI-Augmented Analyst Workflow
AI is used as a working tool at every phase — directed and verified by the analyst (see [plan §7](docs/MASTER_PLAN.md#7-ai-augmented-analyst-workflow)). Every material AI-assisted step is logged in [`ai_log.md`](ai_log.md): the task, the output, how it was checked, issues found, and time saved.

## Environment
Work runs **locally** (VS Code + Python) against **Azure PostgreSQL**. Results are shared through the live dashboard, the [final report](docs/final_report.md) and the committed exports; no notebook is used (dropped 2026-12-04, [Decision Log](docs/MASTER_PLAN.md#8-decision-log)). Raw data is not republished — download it from the [official Divvy source](https://divvy-tripdata.s3.amazonaws.com/index.html). Setup steps: [`docs/SETUP.md`](docs/SETUP.md).

## Repository map
The single list of what is in this repo. Every new file is added here in the same change.

**Read in this order:** README → `docs/project_charter.md` → `docs/data_notes.md` → `docs/analysis_results.md` → [`docs/final_report.md`](docs/final_report.md).
**Run in this order:** follow [`docs/SETUP.md`](docs/SETUP.md) — scripts are numbered `00` → `01` → `02`.

| Path | What it is | Phase |
|---|---|---|
| **Start here** | | |
| `README.md` | Question, answer, environment, this map | All |
| **Plan** | | |
| [`docs/project_charter.md`](docs/project_charter.md) | Business task, stakeholders, hypotheses + thresholds, scope, approval | Ask |
| [`docs/MASTER_PLAN.md`](docs/MASTER_PLAN.md) | How the project runs: tools, levels, milestones, AI workflow, **Decision Log** | All |
| **Data** | | |
| [`docs/data_notes.md`](docs/data_notes.md) | Source, licence, ROCCC, definitions, limitations, R1–R10 summary | Prepare |
| [`docs/raw_checks_results.md`](docs/raw_checks_results.md) | Full R1–R10 output (counts only) — evidence behind `data_notes.md` | Prepare |
| [`docs/analysis_results.md`](docs/analysis_results.md) | Analyse results: H1–H3 verdicts and every metric, each traced to its SQL file and run date (Levels 1–3, 2024 check, test proposal) | Analyse |
| **Report** | | |
| [`docs/final_report.md`](docs/final_report.md) | Final report for Moreno (standalone, ≤ 1,500-word body): answer, findings, recommendation, test, data needs, limits | Act |
| `docs/final_report.docx` | Word copy built from `final_report.md` (same text and chart) — for sharing outside GitHub | Act |
| [`docs/img/l3_targets.svg`](docs/img/l3_targets.svg) | Level 3 chart used in the report (built by `scripts/07_chart_l3.py`) | Act |
| `docs/img/l3_targets_editable.pptx` | Same chart as an editable PowerPoint slide (built by `scripts/08_chart_l3_pptx.py`) | Act |
| [`docs/tableau_build_guide.md`](docs/tableau_build_guide.md) | Click-by-click guide to rebuild both dashboard pages in Tableau Public (fixed names, text standard), with a check value per sheet | Share |
| **How-to guides** | | |
| [`docs/SETUP.md`](docs/SETUP.md) | Step-by-step setup and run guide (Windows / macOS) | All |
| [`docs/CODING_STANDARDS.md`](docs/CODING_STANDARDS.md) | Header, comment and style rules for all code | All |
| **Code — Python** (`scripts/`, run in number order) | | |
| `scripts/db.py` | Shared database connection; reads `DB_*` settings. Imported by other scripts | All |
| `scripts/00_setup_db.py` | Creates schemas `raw`/`ref`/`clean`, raw tables and station decisions; safe to re-run | Prepare |
| `scripts/01_raw_checks.py` | R1–R10 checks on the CSV files (read-only) → `docs/raw_checks_results.md` | Prepare |
| `scripts/02_load_raw.py` | Loads one CSV into `raw.trips`, all-or-nothing, logged | Prepare |
| `scripts/run_sql.py` | Runs a `.sql` file in the database named on its line 1 (`-- database: DB_NAME` = your project database), read-only by default — PostgreSQL's answer to `USE` | All |
| `scripts/03_clean.py` | Runs `sql/03_clean.sql` in one transaction, checks raw = removed + kept, lists stations to review | Process |
| `scripts/04_export_l1.py` | Exports the Level 1 summary tables to `exports/` (read-only; checks the files add up to all clean trips) | Analyse → Share |
| `scripts/05_export_l2.py` | Exports the Level 2 summary tables to `exports/` (read-only; checks the files add up to all clean trips) | Analyse → Share |
| `scripts/06_score_l3.py` | Level 3: exports the piece and tourist tables and scores each piece with criterion v2 → `exports/l3_*.csv` (read-only; writes nothing if a check fails) | Analyse → Recommend |
| `scripts/07_chart_l3.py` | Draws the Level 3 chart for the final report from `l3_scoring.csv` + `l3_station_reach.csv` → `docs/img/l3_targets.svg` (no database; stops if the data no longer matches the chart's design) | Act |
| `scripts/08_chart_l3_pptx.py` | Same chart as an **editable** PowerPoint slide (native chart: right-click → Edit Data) → `docs/img/l3_targets_editable.pptx` (no database; same checks) | Act |
| **Code — SQL** (`sql/`, run in number order) | | |
| `sql/00_schemas.sql` | Schemas: `raw` (as received), `ref` (decisions), `clean` (results, incl. Analyse summary tables `l1_*`) | Prepare |
| `sql/01_load.sql` | Raw tables `raw.trips`, `raw.load_log` + duplicate guard (run by `00_setup_db.py`) | Prepare |
| `sql/02_ref_station_map.sql` | Station decisions as data: exclude depots (C8), keep temporary docks, with reasons | Process |
| `sql/03_clean.sql` | Cleaning rules C1–C8 → `clean.trips_all`, `clean.trips` (view), `clean.rule_log` | Process |
| `sql/04_analyse_l1.sql` | Level 1: summary tables `clean.l1_trip_counts`, `clean.l1_ride_length` + built-in checks → metrics M1–M6 and H3 verdict (2025). Run with `run_sql.py --allow-write` | Analyse |
| `sql/05_analyse_l2.sql` | Level 2: station, corridor and segment tables (`clean.l2_*`) + built-in checks 4a–4g → H1/H2 verdicts, segments S1–S4, unique total, 2024 stability. Run with `run_sql.py --allow-write` | Analyse |
| `sql/06_analyse_l3.sql` | Level 3: non-overlapping pieces (Core, Station-only, Route-only, Time-only) + top-10 tourist stations (`clean.l3_*`) + built-in checks 3a–3d (pieces must match Level 2 exactly). Run with `run_sql.py --allow-write` | Analyse |
| **Code — check queries** (`sql/checks/`, read-only, run by hand) | | |
| `sql/checks/01_load_reconciliation.sql` | Raw load complete? rows per file vs R1 → data_notes §8 | Prepare |
| `sql/checks/02_station_review.sql` | Operational-looking station names → C8 decisions | Process |
| `sql/checks/03_temp_station_distance.sql` | Temporary vs permanent dock distance → no-merge decisions | Process |
| `sql/checks/04_post_clean_validation.sql` | Clean-table rule checks + trace-back to raw → data_notes §10 | Process |
| `sql/checks/05_db_size.sql` | Database and schema sizes (storage check) | Prepare |
| **Data exports** (`exports/`, for Tableau Public) | | |
| `exports/l1_trip_counts.csv` | Trips per year × month × weekday × hour × rider type × bike type × station flags (counts only) | Share |
| `exports/l1_ride_length.csv` | Ride-length quartiles per year × rider type × slice | Share |
| `exports/l2_segment_counts.csv` | Trips per year × rider type × segment flags (S1–S4, any segment, coverage) | Share |
| `exports/l2_station_stats.csv` | Trips per station per year (either end), rank, top-50 and H2-set flags, member share | Share |
| `exports/l2_member_corridors.csv` | Member corridors per year (≥ 1,000 trips, member share ≥ 70%) | Share |
| `exports/l2_segment_sizes.csv` | Ready to chart: trips per year × rider type × segment (S1–S4, unique total), decided and literal H1 window | Share |
| `exports/l2_scorecard.csv` | Ready to chart: every hypothesis verdict for 2024 and 2025 (computed in SQL), held/shifted | Share |
| `exports/l3_piece_counts.csv`, `exports/l3_tourist_stations.csv` | Level 3 inputs, for checking | Recommend |
| `exports/l3_scoring.csv` | Level 3 scoring: size and reachability side by side per piece, candidates at 3% and 5% floors, rank | Recommend |
| `exports/l3_station_reach.csv` | 2025 casual trips a campaign at the 22 member-heavy stations reaches (= S2), split into Station-only and Core-at-stations; Core trips on corridors away from them | Recommend |
| **AI evidence** | | |
| [`ai_log.md`](ai_log.md) | Every material AI use: task, check, issue found | All |
| [`prompts/`](prompts/README.md) | Reusable prompt templates by phase (`01_ask.md`, `02_prepare.md`, `03_process.md`, `04_analyse.md`, `05_share.md`, …) | All |
| [`docs/before_after_v1_v2.md`](docs/before_after_v1_v2.md) | v1 vs v2 comparison: method, proof, where AI helped / was wrong | Prepare → |
| **Config** | | |
| `requirements.txt` | Python packages and which script uses each | All |
| `.env.example` | Template for database settings → copy to `private/.env` | All |
| `.gitignore`, `LICENSE` | Files git ignores; project licence | — |
| **Not in the repo (local only)** | | |
| `private/` | Personal notes, credentials (`.env`) — excluded from git | — |
| Raw CSV files | Download from the official source (licence) — see `docs/SETUP.md` step 5 | — |

No `notebooks/` folder (the planned Colab viewer was dropped, Decision Log 2026-12-04). The dashboard link is at the top of this README, so no `dashboard/` folder is needed.
