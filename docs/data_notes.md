# Data Notes — Cyclistic (Divvy) Trip Data

> Prepare phase — signed off 2026-11-30. Tags: [E] evidence · [A] assumption · [U] unknown.

## 1. Source
| Item | Value | Tag |
|---|---|---|
| Publisher | Lyft Bikes and Scooters, LLC ("Bikeshare"), operator of Chicago's Divvy service | [E] licence page |
| Data owner | City of Chicago | [E] licence page |
| Download page | https://divvy-tripdata.s3.amazonaws.com/index.html | [E] verified by analyst 2026-11-30 |
| Case framing | Cyclistic = fictional company; Divvy data used as proxy (Google Data Analytics capstone) | [E] case brief |
| Download dates (local file dates) | 2024 files: monthly, Feb 2024 – Jan 2025 · 2025 files: all 2026-06-23 | [E] file metadata |
| Same version as current download page? | Yes — checked by analyst against the download page, 2026-11-30 | [E] analyst check |

## 2. Licence
- Licence: [Divvy Data License Agreement](https://www.divvybikes.com/data-license-agreement) (verified 2026-11-30). Allows copying, modifying and distributing the data within your own product, service or analysis. [E]
- Prohibited: hosting or distributing the data **as a stand-alone dataset**. [E]
- Licence can be revoked at any time. [E]
- **This project:** raw files are **not** republished. Viewers are linked to the download page above. The repo holds only a small sample and aggregates used within this study. (Decision Log, 2026-11-30)

## 3. Files
| Item | Value | Tag |
|---|---|---|
| Files | 24 monthly CSVs, `YYYYMM-divvy-tripdata.csv`, Jan 2024 – Dec 2025 | [E] |
| Total size | 2.30 GB (2,303,423,500 bytes) | [E] |
| Columns | 13: `ride_id`, `rideable_type`, `started_at`, `ended_at`, `start_station_name`, `start_station_id`, `end_station_name`, `end_station_id`, `start_lat`, `start_lng`, `end_lat`, `end_lng`, `member_casual` | [E] header of 202501; all files → R2 |
| Grain | One row = one trip. `ride_id` is a trip key — **no rider identifier** | [E] |
| Row counts per month | → R1 | |
| Primary / check year | 2025 primary; 2024 stability check | [E] charter |

## 4. ROCCC
| Criterion | Assessment | Tag |
|---|---|---|
| Reliable | First-party operational data; R1–R10 found no structural faults (columns, parsing, categories all clean); known issues are measured and listed in §7 | [E] R1–R10 |
| Original | Primary source (operator) | [E] |
| Comprehensive | All trips, but no rider ID, demographics, pricing paid or trip purpose | [E] |
| Current | Covers to Dec 2025; analysis Nov 2026 | [E] |
| Cited | Published by operator under a public licence | [E] |

## 5. Definitions (public, fixed before cleaning)
| Term | Definition |
|---|---|
| `ride_length` | `ended_at − started_at`, in **minutes** |
| `day_of_week` | 1 = Sunday … 7 = Saturday |
| Weekend | Saturday + Sunday |
| Seasons | Summer Jun–Aug · Autumn Sep–Nov · Winter Dec–Feb · Spring Mar–May |
| Commute windows | Weekdays 07:00–09:00 and 16:00–18:00 |
| Trip time zone | `started_at`, `ended_at` and all fields derived from them (hour, day, month, season) are **Chicago local time**, stored without a zone and never converted. Commute windows etc. are Chicago time. | [A] → R7 |
| Audit time zone | `loaded_at`, `logged_at`, `built_at` are absolute moments (timestamptz), shown in the analyst's zone via `DB_TIMEZONE` (Australia/Melbourne) | Rule |

## 5b. Station decisions (reference data)
Stored as rows in `ref.station_map` (seed: `sql/02_ref_station_map.sql`), each with reason, evidence and date. The cleaning SQL contains no station names.
Queries: [`sql/checks/02_station_review.sql`](../sql/checks/02_station_review.sql), [`sql/checks/03_temp_station_distance.sql`](../sql/checks/03_temp_station_distance.sql).

| Decision | Stations | Evidence |
|---|---|---|
| Exclude (C8) — operational, not customer rides | Hastings St Depot LWS, Hubbard St Depot, Base - 2132 W Hubbard, w. Chicago Warehouse, West - Chi - Cassette Repair | keyword search, start + end stations |
| Keep, not merged — temporary docks | Franklin St & Adams St (Temp), Wood St & Taylor St (Temp): no permanent name in data · Kildare Ave … TEMPORARY: 448 m from permanent dock (> 200 m rule) | distance query |
| Keep — false positive of keyword search | Public Rack - Mobile Ave & Archer Ave ("Mobile" is the street) | name review |

## 6. Limitations
- No rider ID: results are shares of **trips**, never riders; conversion cannot be observed.
- No pricing or payment data: no $ value.
- Behaviour ≠ intent to buy a membership. [A]
- Station fields may be blank (e.g. dockless e-bikes) → R8.

## 7. Raw checks R1–R10 (before cleaning; nothing changed)
Full output: `docs/raw_checks_results.md` · script: `scripts/01_raw_checks.py` (DuckDB, all columns read as text).
"Proposed action" = [A] for Process; not applied yet.

| # | Check | Result [E] | Proposed action [A] |
|---|---|---|---|
| R1 | Row count per file | 11,413,562 rows total (2024: 5,860,568 · 2025: 5,552,994); recorded per month | Baseline for Process reconciliation |
| R2 | 13 columns, same order | All 24 files match | None |
| R3 | `ride_id` null / duplicate | 0 null; 0 within-file; **211 across files** — all in both 202405 and 202406; same trip, only timestamp precision differs (ms added from Jun 2024) | Keep one copy (by trip start month) |
| R4 | Timestamps | All parse. 256 with `ended_at` < `started_at` (72 on DST fall-back days); 496 zero-length | Exclude negative + zero; count each |
| R5 | Category values | `rideable_type`: electric_bike, classic_bike, electric_scooter · `member_casual`: member, casual — no nulls or stray values | **Decided:** e-scooters out of scope (144,337 trips) — excluded and counted in Process |
| R6 | Duration range | < 1 min: 277,923 · > 24 h: 13,181 (82% casual) · max 26.2 h | **Decided:** keep 1 min ≤ ride_length ≤ 24 h (1,440 min); also removes R4 negatives/zeros and R7 DST negatives |
| R7 | Daylight saving | 0 trips in non-existent spring hour; 72 negative durations on fall-back days | Treated under R4 rule |
| R8 | Station / coord blanks | Electric bike: ~33% blank start station, ~34% blank end · scooter: ~47–49% · classic: 13,122 blank end station + 12,767 blank end coords | **Major limit for H2** — station analysis covers only trips with stations; state coverage |
| R9 | Station name ↔ ID | 2024: 48 names with >1 ID · **2025: 1,511 of 1,893** — IDs re-coded in 2025 (e.g. numeric → `CHI…` format) | Use station **name** as key, not ID; check renames |
| R10 | Month edges | File assignment changed mid-2024: Jan–May 2024 files hold trips by **start** month; from Jun 2024 by **end** month (trips starting previous month). Causes the R3 overlap | Assign month by `started_at` in Process |

## 8. Raw load to PostgreSQL (Prepare exit)
Loaded with `scripts/02_load_raw.py` into `raw.trips` (all columns as text, one transaction per file). Load log (re-checked 2026-12-01): 24 attempts, one per file, all ok; files loaded in parallel between 15:15 and 15:28 (~13 min wall clock). Evidence: `raw.load_log`. Query: [`sql/checks/01_load_reconciliation.sql`](../sql/checks/01_load_reconciliation.sql).

| Check | Result | Tag |
|---|---|---|
| Files loaded | 24 of 24 | [E] `raw.load_log` |
| Rows per file vs CSV | All 24 match | [E] loader output |
| Rows per file vs R1 | All 24 match | [E] compared with `docs/raw_checks_results.md` |
| Total rows in `raw.trips` | 11,413,562 = R1 total | [E] `SELECT count(*) FROM raw.trips` |
| Rows changed or removed | None (raw kept as delivered) | [E] design + counts |

Reconciliation baseline for Process: **11,413,562 rows**. Every cleaning rule must account for the difference between this number and the clean row count.

## 9. Cleaning results (Process exit)
Built by `scripts/03_clean.py` (`sql/03_clean.sql`, rules C1–C8) on 2026-11-30 in 820 s. Evidence: `clean.rule_log`.

| Step | Rows | Casual | Member |
|---|---:|---:|---:|
| raw.trips | 11,413,562 | 4,151,155 | 7,262,407 |
| − C1 e-scooter | 144,337 | 85,215 | 59,122 |
| − C2 duplicate ride_id | 211 | 132 | 79 |
| − C3 length outside 1 min – 24 h | 285,316 | 151,393 | 133,923 |
| − C8 operational station | 134 | 14 | 120 |
| **= clean.trips** | **10,983,564** | **3,914,401** | **7,069,163** |

- Reconciliation exact: raw = removed + kept, in total and for each rider type. [E]
- Coordinates present but not numeric: 0. Unreviewed operational-looking stations: none. [E]
- **Cleaning removed casual trips more than member trips:** 5.7% of casual vs 2.7% of member trips (3.8% overall). Main drivers: scooters (59% casual) and the > 24 h limit. Casual shares in Analyse are therefore of *valid bike trips*, and this is stated with every casual metric. [E]

## 10. Post-clean validation (Process sign-off)
Counts reconciling (§9) proves nothing was lost; these checks prove the clean rows are right. Run 2026-12-01 on `clean.trips`. Query: [`sql/checks/04_post_clean_validation.sql`](../sql/checks/04_post_clean_validation.sql).

**Rule checks — all must be 0** [E]
| Check | Result |
|---|---:|
| ride_length outside 1 min – 24 h | 0 |
| e-scooters | 0 |
| null ride_id / started_at / member_casual | 0 |
| day_of_week outside 1–7 | 0 |
| duplicate ride_id | 0 |
| years present | 2024, 2025 only |

**Trace-back — 5 random clean rows vs their raw row** [E]
Joined on `ride_id` + `src_file`. In all 5: clean start time = raw start time, and `day_of_week` matches the weekday (1 = Sunday). Weekdays also checked by hand against a calendar (e.g. 2024-08-25 = Sunday → 1; 2025-11-06 = Thursday → 5).

**Independent cross-checks** [E]
| Number | From raw checks | From a different step | Match |
|---|---|---|---|
| Rows per file (24 files) | R1 (DuckDB) | Loader's own CSV row count | ✅ all 24 |
| Duplicate trips across files | R3: 211 | C2 removed: 211 | ✅ |
| E-scooter trips | R5: 144,337 | C1 removed: 144,337 | ✅ |

**Known definitions, recorded not changed**
- Weekdays include US public holidays (e.g. 4 July). Small effect; stated with H1.
- Trip times assumed Chicago local time [A] — standard for this source and consistent with R7 (no trips in the non-existent spring hour).

## 11. Known issues found after Process (exploration of exports, 2026-12-02)
Found by profiling the exported summaries; **recorded, not changed** — none affects a verdict.

| Issue | Size | Effect | Decision |
|---|---|---|---|
| Station spelling variants in the same year (e.g. "Navy Pier" / "NAVY PIER", "Leavitt St & North Ave" / "Leavitt St/North Ave", names with and without "*") | 2025: 20 groups, 26,440 trips under the minor spelling (0.3%); 2024: 6 groups, 46,943 | H2 station set unchanged (2025 rank-50 cut-off 34,792 trips; no merged variant reaches it); corridors may be slightly undercounted | Not merged: a "*" name may be a separate dock — merges need evidence (§5b rule) |
| Possible operational names not in `ref.station_map`: "Hastings LWS", "NEW HASTINGS " | 661 + 42 trips (≈ 0.006%) | Negligible | Not excluded; candidates if `clean.trips` is ever rebuilt |
| Station names with stray spaces | 13 names | Counted as separate names | As above |
| "Navy Pier" (any spelling) absent from 2024 clean data; #2 casual station in 2025 (49,610 trips touching it) | 2024 only | 2024 top-10 tourist list (`clean.l3_tourist_stations`) includes Wells St & Concord Ln (#10) instead; only the 2024 tourist shares change | Recorded, not changed: the Level 3 tourist gate uses 2025 only. Found 2026-12-03 in the `sql/06_analyse_l3.sql` run |
| E-bike trips without a start station | 31.7% of 2025 e-bike trips (0% for classic bikes) | Limits station and corridor coverage (§2 coverage lines) | Stated with every station-based result |

Source: profiling of `exports/l2_station_stats.csv` and `exports/l1_trip_counts.csv`, 2026-12-02.
