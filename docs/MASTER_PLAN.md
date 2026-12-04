# Master Plan — Cyclistic Bike-Share: From Usage Patterns to Conversion Targets | AI-Augmented Workflow

> This file is the single source of truth. If work doesn't trace to a line here, it doesn't get built.
> Change this plan deliberately (commit message starts with `plan:`), never silently.

## Role
**Data Analyst, Cyclistic marketing analytics team.** Reports to Lily Moreno (Director of Marketing).
- **I own:** the analysis, its rigour and limitations, and a recommendation to Moreno.
- **Moreno owns:** the marketing strategy and which recommendation goes forward.
- **Executive team owns:** final approval.

## 1. North Star
**Stakeholder goal (owned by Lily Moreno):** design marketing strategies that convert casual riders into annual members.

**Business question (assigned to me):** How do annual members and casual riders use Cyclistic bikes differently — and which differences point to the strongest conversion targets, so Moreno can choose where and when to focus her first conversion campaign and test whether it works?

**Plain version (README, slides, posts):** Where and when do casual riders already ride like members — so marketing knows where to focus first?

**The Answer (top-level definition of done):** the project is complete only when this sentence can be filled with real, verified numbers and sits at the top of the README:
> *"~X% of 2025 casual trips match member-like patterns (weekday, commute hours, high-member stations/corridors); this is the recommended first marketing target: the largest reachable segment above the size floor. Patterns [held / shifted] in 2024. Proposed test: [design] measuring [metric]."*

**Unit of analysis:** trips, not riders. No rider IDs → share of trips ≠ share of people. No dollar value is estimated (revenue is per rider; the data cannot support it).

**Portfolio goal:** A reviewer understands the project in 2 minutes (README), sees a credible insight in 5 (dashboard), and can verify the rigour in 20 (SQL, scripts, AI log).

## 2. Scope Guardrails (the anti-v1 rules)
1. **Data:** Jan–Dec 2025 is the primary analysis year. Jan–Dec 2024 is used for exactly one purpose: a year-over-year stability check (do the L1 patterns and L2 segment size hold?). No other external data.
2. **One tool, one job.** No tool appears just to be on the list.
3. **Size caps:** pipeline ≤ 7 SQL files (was 6; amended 2026-12-03) and no notebook (dropped 2026-12-04); dashboard ≤ 2 pages; final report ≤ 1,500 words in the body (appendix not counted, 2026-12-04). See Decision Log.
4. **No frameworks/config systems.** No schema-config JSON, no generic pipeline engine. Plain, readable code beats reusable code here.
5. **Finish before deepening.** Level 1 is published before Level 2 starts; Level 2 before Level 3.
6. **Everything defensible live.** If I can't explain it without notes, it's cut.

## 3. Tool Roles
| Tool | Job | Not used for |
|---|---|---|
| PostgreSQL (Azure) | Load raw data, cleaning rules, all aggregations | Charts |
| Python — local (VS Code + Claude Code) | Raw checks, loading to Postgres, exports, Level 3 scoring (reads `sql/06` exports, applies criterion v2 with built-in checks, writes the scoring CSV) | Repeating SQL work |
| ~~Python — Colab~~ | **Dropped 2026-12-04** (Decision Log): the planned viewer notebook was not built | — |
| Tableau Public | Stakeholder dashboard | Analysis |
| Excel (stored in Google Drive, not GitHub) | Reconciliation, spot-checks (not Level 3 scoring — done by script) | Raw data |
| Google Docs / README | Final report | — |
| AI (Claude/Gemini) | Drafting code, reviewing logic, critiquing writing | Final judgement, unverified numbers |

### 3.1 Working environment — local vs hybrid
| Term | Meaning in this project |
|---|---|
| **Local** | All working steps (Prepare → Analyse) run on my machine in VS Code, connected to Azure Postgres. Credentials in `private/.env`. |
| **Hybrid** | *(Planned, not used.)* Local for the work plus a Colab viewer notebook at Share — dropped 2026-12-04. |
| **Colab ↔ database** | Never connected — no notebook was built (2026-12-04). |

| Stage | Environment |
|---|---|
| Prepare, Process, Analyse | Local |
| Share | Local (exports → Tableau Public; final report and charts) |

## 4. The Three Levels
| Level | Question | Deliverable | Done when |
|---|---|---|---|
| **1 Describe** | How do casuals and members ride differently? | Clean dataset, 4–6 core metrics, dashboard page 1 | H3 verdict (3 parts, pass/fail) and metrics M1–M6 recorded in `docs/analysis_results.md`, each with its source query and run date · every casual figure labelled "share of valid casual bike trips" · dashboard page 1 shows only numbers from that file · README status updated → Publish milestone 1 |
| **2 Segment** | Which casual trips already look like member trips, and what share are they? | Rule-based segmentation of casual trips (e.g. weekday commute-hour, high-member stations/corridors) | H1 and H2 verdicts against charter §6 thresholds (H1 with literal-window sensitivity; H2 with station coverage) · segments S1–S4 defined in plain English **before** the data, each sized as % of 2025 casual trips (never riders), with overlaps and the unique total · ≥ 1 segment combines where (stations/corridors) and when (day/hour) · 2024 stability table (H1–H3, held/shifted, one line of interpretation) · all recorded in `docs/analysis_results.md` §2–§3 with source query and run date · dashboard page 2 only from that file → **Publish milestone 2** |
| **3 Recommend** | Which segments are the strongest conversion targets for Moreno, and how could she test them? | Segments scored on size and reachability (shown separately, not combined; criterion v2 in §8); A/B or geo test design; list of data Cyclistic needs to measure real conversion | Criterion fixed before analysis; every assumption labelled; recommendation to Moreno includes a success metric |

**Known limitation to state up front:** no rider IDs → individual conversion cannot be observed. Level 2/3 estimate around this; they don't pretend otherwise.

## 5. Phases & Milestones (~10 hrs/week)
| Wk | Phase | Output | Exit criteria |
|---|---|---|---|
| 1 | Ask | `docs/project_charter.md`: question, stakeholders, success metrics, out-of-scope | Every section earns its place; §1 readable alone; reviewed |
| 1–2 | Prepare | Data downloaded, loaded to Postgres, `docs/data_notes.md` (source, licence, ROCCC, limitations) | Raw row count recorded per month |
| 2–3 | Process | `sql/02_ref_station_map.sql`, `sql/03_clean.sql`, `scripts/03_clean.py` → `clean.trips`, `clean.rule_log` | Reconciliation table: raw → each rule → clean |
| 3–4 | Analyse L1 + Share L1 | Metrics SQL, dashboard page 1, README v1 | **Publish milestone 1** |
| 5 | Analyse L2 | Segmentation SQL (`sql/05_analyse_l2.sql`), results §2–§3, dashboard page 2 with hypothesis scorecard | **Publish milestone 2** |
| 6 | L3 + Act | Scoring (`sql/06_analyse_l3.sql` + `scripts/06_score_l3.py`), results §4, test proposal §5 (`docs/analysis_results.md`), final report with one Level 3 chart | **Publish milestone 3** |

## 6. Repo Structure
The single source of truth is the **[Repository map in the README](../README.md#repository-map)** — one line per file, with read and run order. It is not repeated here, so it cannot go out of date.
Rule: any new file or folder is added to that map in the same change.

## 7. AI-Augmented Analyst Workflow
The project demonstrates how an analyst **directs and verifies** AI at each phase. Evidence: prompt library, AI log, one before/after case.

### 7.1 Per-phase use
| Phase | Delegate to AI | Analyst owns |
|---|---|---|
| Ask | Challenge the question, list hidden assumptions | Final question & scope |
| Prepare | Draft data notes, ROCCC review | Verifying source & licence facts |
| Process | Draft cleaning SQL, suggest edge cases | Reconciliation, which rules apply |
| Analyse | Draft queries, propose segment definitions, code review | Recomputing every number |
| Share | Chart options, tighten wording | Which story to tell |
| Act | Stress-test recommendation, draft test design | Recommendation & assumptions (final call: Moreno) |

### 7.2 Rules
- Log every material use in `ai_log.md`: task → output → how verified → issue found → time saved.
- Never accept an AI number without recomputing it from the data.
- Target ≥ 3 logged cases where AI was wrong and I caught it.
- Report closes with: "Where AI helped, where it failed, what I'd do differently."

### 7.3 Publishing standard
- Prompts and AI log entries are summarised and generalised for publication.
- Credentials live in environment variables (`.env`) and are never committed.
- Before each push, run a quick secret scan on staged changes.

## 8. Decision Log
| Date | Decision | Why |
|---|---|---|
| 2026-12-04 | **Colour standard — one meaning per colour, in every output** (dashboard, report charts, editable chart, Word report, deck): Casual `#257DE0` · Member `#F47230` · Channel High `#1F5FAD` · Channel Medium `#6FA6E8` · Pass `#1B6E3A` / Fail `#B3261E` (always with the word) · Ink `#14213D` · Soft text `#4A5568` · Paper `#FBFBF8` · Tint `#EEF3FB` · Rule `#D6DCE6`. Level 3 chart labels in plain words ("Ranked 1st", "Too small to target") derived from the ranks. Fonts unchanged: Calibri in Office files, Space Grotesk + Inter in the deck. Dashboard steps: tableau_build_guide Part O | Blue meant *casual* on the dashboard but *High channel* in the report chart — a reader moving between them would misread one. Pairs checked with the dataviz palette validator (casual/member CVD ΔE 26.6; High/Medium 22.6); orange and light blue are below 3:1 on white, so every mark carries a written label. Analyst labels ("rank 1 (tie) at 3% floor") were not readable by executives in 5 seconds |
| 2026-12-04 | **No notebook — Colab viewer dropped.** §2 cap, §3 tools, §3.1 environment updated; README and charter synced; O3 (Colab → Azure) closed as not needed | Its job — let a reviewer see results without a database — is already done by the live dashboard, the standalone final report, the committed exports and the scripts that rebuild every chart. A plan item that won't be built makes the plan look unfinished |
| 2026-12-04 | **Final report cap = body only:** the 1,500-word limit applies to the report body (1,482 words); the appendix (22-station list, sources for reviewers; 186 words) is reference material and not counted | An appendix is looked up, not read through; keeping the station list and sources out of the body keeps the report standalone without cutting findings |
| 2026-12-04 | **Report chart aligned with the editable PowerPoint chart** (amends the chart row above): `scripts/07_chart_l3.py` now mirrors `scripts/08_chart_l3_pptx.py` — same title, *segments* wording, rank labels with ties marked, three callout cards, same footnote; the 3% / 5% floors are written in the labels, no longer drawn as lines. Word report rebuilt with the new image | User found the report image and the PowerPoint chart said different things; one design in both places, and floors as text stay correct when the editable chart is changed |
| 2026-12-04 | **Final report format:** `docs/final_report.md` is the source; `docs/final_report.docx` is a Word copy built from it (user uploads to Drive). Report is **standalone**: neutral voice in the body (first person only in §9 Reflection), every term defined where first used (H1–H3, [A], member-heavy station/route, the four segments, tourist check, size floor), no file names in the body — sources and the 22-station list in an appendix. **Editable chart:** `scripts/08_chart_l3_pptx.py` → `docs/img/l3_targets_editable.pptx` (native PowerPoint chart; floors written as text, not drawn lines). A whole-project slide deck (~8 slides) follows | Readers (Moreno, hiring managers) do not have the repo open; undefined labels and file names made the first draft depend on it. User asked for a chart they can adjust themselves; a native chart stays editable, an image does not |
| 2026-12-04 | **Level 3 outputs updated** (§5 week 6): the planned *assumptions sheet* and *scenario model* are replaced by the scoring script and `l3_scoring.csv` ([A] channel scores with reasons) and §5's [A] items. **One Level 3 chart, in the final report only** (not the dashboard — 2-page cap; not §4 — the table does that job): pieces as bars **sorted by rank, not size**; bars **coloured by channel** (High / Medium); Station-only + Core bracketed as *one campaign: 22 stations = 11.8%*; Time-only noted *held back only by an unconfirmed app assumption [A]*; subtitle says the bars are the 33.5% of casual **trips** that look member-like. Built by a script from `l3_scoring.csv` and `l3_station_reach.csv`. Test proposal: **stations first** (Cyclistic controls them, can start now), app test later only if the capability exists, never both at once on the same riders | v2 replaced the scenario model; a reviewer would look for files that don't exist. Size-sorted bars would show the biggest piece as the winner — the opposite of the finding. Stations-first chosen by the analyst for certain feasibility; loyalty/community argument kept as [A] |
| 2026-12-03 | **SQL file cap ≤ 6 → ≤ 7** to allow `sql/06_analyse_l3.sql` (Level 3). Recorded honestly: the cap was already full at 05 (row 2026-12-02) and 06 was written and run before this was noticed (ai_log row 29) | Merging 06 into 05 would mean re-running Level 2 and mixing two levels in one file — more risk to protect a number. One SQL file per analysis level is not scope creep; the cap's purpose (no over-engineering) still holds |
| 2026-12-03 | **Criterion v2 amended before scoring:** (a) tourist gate compares each piece with all casual trips using the **same per-trip measure**, among trips with a station — no fixed 12.6%; (b) R-stability bands High ≥ −10%, Medium −10% to −25%, Low < −25%; (c) R-channel [A] fixed in `scripts/06_score_l3.py`: Core High, Station-only High, Route-only Medium, Time-only Medium (one-line reason each in `l3_scoring.csv`); (d) ties in reachability are **reported, not broken by size** — Moreno decides | (a) 12.6% was top-10 station-touches ÷ all casual station-touches (368,837 / 2,929,421; a trip can count twice) — a different unit from trip shares, and never recorded; (b) v2 did not define "stable"; (c)–(d) found while drafting the script, decided before any Level 3 data was scored |
| 2026-12-03 | Level 3 tools: `sql/06_analyse_l3.sql` computes the pieces and tourist share; a Python script applies criterion v2, runs the checks and exports the scoring CSV. Excel no longer used for Level 3 scoring (§3 updated) | Criterion v2 requires ranking by script; every number must trace to code. A manual Excel table could not enforce the checks |
| 2026-12-03 | **Level 3 criterion v2** (supersedes 2026-11-30 row). Rank **non-overlapping pieces**: each trip in exactly one, in this order: Core = S4 = S1 and (S2 or S3); Station-only = S2, not S1; Route-only = S3, not S1, not S2; Time-only = S1, not S2, not S3 (pieces sum to the unique total). (1) **Size** = % of 2025 casual trips; floors **3% and 5% both reported** — if the winner changes, report says the result depends on the floor. (2) **Gate:** tourist share (trips touching top-10 casual stations) < the all-casual average, same per-trip measure, among trips with a station (amended 2026-12-03, row above). (3) **R-stability:** share change 2024→2025, relative; High ≥ −10%, Medium −10% to −25%, Low < −25% (bands amended 2026-12-03, row above). (4) **R-channel [A]:** named audience + channel Cyclistic controls (office districts → employer offer; universities → student plan; time-only → in-app push, assumes app data). (5) Among pieces clearing floor + gate, reachability decides; size and reachability shown side by side, never combined; ranking done by script. Findability dropped as a score (caveat on Time-only only) | Draft v1 checked against L2 exports: findability and tourist share were decided by segment definitions (S2 has 0 top-10 tourist stations; S2–S4 have stations by construction); segments overlap (S4 = S1 and (S2 or S3); S2 and S3 also overlap) → double counting; a single 5% floor removed S4 (4.3%) by 0.7 pts. Reachability can't be observed in trip data → every reachability score is [A] |
| 2026-12-03 | No `tests/` folder | SQL checks already live in `sql/checks/`; Level 3 adds scoring, not code — a test suite would add scope without value |
| 2026-12-02 | Dashboard = **one Tableau Public workbook, `Cyclistic: Casual riders vs members`**, tabs `1. How they ride` and `2. When and where`, worksheets hidden. The name is fixed; publish with **Save only, never Save As** | Save As with a new name creates a new viz and a new link (happened once on 2026-12-02). One link for reviewers; the old Level 1 viz stays until the new link is confirmed |
| 2026-12-02 | **Dashboard text standard** for both pages: headline = number + fact, ≤ 12 words, number visible on the page; one-line footnote (how to read · scope · definitions · data credit · link); no internal codes on the page (S1, H1; decided/literal → *wide*/*narrow*). Page 1 text updated to match | Readers are Moreno and the executives, and hiring managers — all skim. The page 1 headline (~25 words) and the first page 2 draft broke this; the method lives in the repo |
| 2026-12-02 | **No year or rush-hour filters** on page 2 | The Scorecard already shows 2024 beside 2025 and Segments shows both windows; filters would hide those comparisons and make check values depend on clicks |
| 2026-12-02 | Dashboard page 2 includes a **hypothesis scorecard**: H1 (both windows), H2, and H3's three parts including the duration FAIL; the median gap comes from `exports/l1_ride_length.csv` | Page 1 shows only H3's passing parts (weekend, summer); every pre-set verdict, including the FAILs, belongs on the dashboard |
| 2026-12-02 | Level 2 segmentation done in SQL (`sql/05_analyse_l2.sql`), not in a notebook as §3/§5 planned | All trips are in PostgreSQL; one SQL file per level keeps the checks next to the build; the notebook stays for the Share-phase viewer |
| 2026-12-02 | Level 2 SQL kept in **one file**, like Level 1: `sql/05_analyse_l2.sql` builds, checks and prints the results. A build / read-only-results split was tried and reverted before commit; the recorded numbers came from that split run on 2026-12-02, and the result queries were moved back unchanged | Consistency with Level 1 (one file per level). Trade-off accepted: re-reading the results means re-running the file (~10–20 min), which is rare because the data are fixed years |
| 2026-12-02 | **H2 verdict denominator = all 2025 casual trips** (charter §6 wording); the share among casual trips with a station, and the station coverage, are shown beside it (charter §9) | Charter §6 and §9 could be read two ways; decided before the Level 2 run. The verdict uses the literal, stricter reading |
| 2026-12-02 | **H1 commute windows = weekday start hours 7–9 and 16–18** (07:00–09:59, 16:00–18:59). Decided **after** the Level 1 hour profile (M5) had been seen; the literal reading (hours 7–8, 16–17) is reported beside it as a sensitivity check | Chicago rush hour is commonly described as running to about 9–10 a.m. and to 7 p.m.; the window covers the whole rush, not only its peak. Sources differ (WBEZ: peaks 6–8 a.m. and 4–6 p.m.), hence the sensitivity check |
| 2026-12-02 | **Corridor** = a pair of stations, both directions combined; 2025 clean trips with both stations recorded, round trips excluded; **≥ 1,000 trips** in 2025 (all rider types); **member share ≥ 70%**. A segment (sized), not a hypothesis | Captures out-and-back commute routes; 1,000 ≈ 3 trips/day of regular demand; 70% matches H2; fixed before any corridor data was seen |
| 2026-12-02 | **Level 2 segments** (share of 2025 casual trips): S1 weekday trips in the H1 window · S2 trips at a member-heavy top-50 station (H2 set) · S3 trips on a member-heavy corridor · **S4 = S1 and (S2 or S3)** · unique total = casual trips in any of S1–S3, each counted once | Meets charter §5 Actionability (where + when in one segment); unique total avoids double counting in The Answer |
| 2026-12-02 | 2024 stability table applies the same **rules** to 2024's own data (not 2025's station list) | Tests whether the pattern holds, not whether the same stations stay on top |
| 2026-12-02 | Top-50 stations ranked by total 2025 trips (either end); ties broken by station name | Makes "50 busiest" exact and reproducible |
| 2026-12-02 | `sql/checks/` files don't count toward the "≤ 6 SQL files" cap; the cap applies to pipeline files (04 = 5th, 05 = 6th) | They are read-only evidence queries, not pipeline steps |
| 2026-12-02 | Level 2 "Done when" replaced (was: definitions + share only) — see §4 | Same weakness Level 1 had: no checkable finish line |
| 2026-12-01 | Dashboard page 1 built now (Share L1) before Level 2; Tableau Public fed by CSV exports of the Level 1 summary tables (`scripts/04_export_l1.py` → `exports/`, committed; `.gitignore` exception) | Keeps "finish before deepening"; Tableau Public cannot connect to a database; a saved export (not copied printouts) keeps dashboard numbers traceable; aggregates only, allowed by licence |
| 2026-12-01 | Level 1 reads clean.trips once into two summary tables (`clean.l1_trip_counts`: counts; `clean.l1_ride_length`: exact quartiles); all L1 metrics, H3 verdict and later the 2024 stability table read from them. Tables live in schema `clean` with prefix `l1_` (no new schema) | One expensive pass instead of ~20 full scans on B1ms; exact medians because H3 uses a 5-min cut-off; schema kept simple, prefix separates analysis tables from cleaned data |
| 2026-12-01 | Level 1 "Done when" replaced: was the Process criterion (raw→clean reconciliation, already met); now H3 verdict + M1–M6 recorded with source queries, labelled shares, dashboard page 1 from that file only. Charter status DRAFT → Approved 2026-11-30, last amended 2026-12-01 (thresholds unchanged since approval) | Level 1 had no checkable finish line; a results run against a "draft" charter would weaken the thresholds-fixed-before-data rule |
| 2026-11-30 | Plain-language question added; README leads with question + Answer | Meet 2-minute / first-5-lines test for non-analyst readers |
| 2026-11-30 | Title → "From Usage Patterns to Conversion Targets"; branch to be renamed `v2` | Remove rank wording; describe the work |
| 2026-11-30 | Role stated as ownership (me / Moreno / execs); junior/senior wording removed from Role | One stable role; no rank flipping |
| 2026-11-30 | Level 3 renamed Decide → Recommend | Role recommends, does not decide |
| 2026-11-30 | North Star reframed: Moreno owns the goal; my question = usage differences → strongest conversion targets | Old "Should Cyclistic invest…?" is an executive decision — overreach |
| 2026-11-30 | Unit of analysis = trips, not riders; "repeat routes" → "high-member stations/corridors" | No rider IDs; trip share ≠ people share |
| 2026-11-30 | Dollar value removed from The Answer; Divvy pricing no longer needed | Revenue is per rider; trip data cannot support a defensible $ figure |
| 2026-11-30 | Level 3 criterion fixed upfront: size × reachability, scored separately | Prevents moving goalposts; both measurable from the data. [A] reachability by marketing channel — Moreno to confirm |
| 2026-11-30 | Excel (in Drive) replaces Google Sheets in §3 | Syncs with approved Phase 0 baseline |
| 2026-11-30 | All 24 files confirmed 13 columns (manual check) | [E] user check; column order/names still formally verified by R2 |
| 2026-11-30 | H1–H3 "confirmed if" thresholds fixed before data; H2 = top 50 stations by volume, member share ≥ 70%; thresholds compare casuals vs members where relevant | Prevents moving goalposts; "meaningful share" was untestable |
| 2026-11-30 | Charter one-page limit dropped; exit = every section earns its place, §1 readable alone | Content completeness over length; README carries the 2-minute summary |
| 2026-11-30 | R1–R10 run locally (VS Code + Python, 64 GB RAM); Colab role decided before Process (O3) | Avoids 2.4 GB upload per session; local RAM exceeds Colab free tier |
| 2026-11-30 | Public Colab = generic template: connection via env / Colab Secrets, outputs cleared and re-run before publish; viewers get saved outputs + small sample | Real Azure setup stays private; tracebacks can leak host names |
| 2026-11-30 | No public copy of raw Divvy data; viewers are linked to the official source + exact file list | Licence bars distributing the data as a stand-alone dataset |
| 2026-11-30 | Environment defined (§3.1): local for all working stages; Colab = viewer notebook only. O3 deferred to Share; default no Colab ↔ DB connection | Avoids firewall exposure with no current need; removes local/hybrid ambiguity |
| 2026-11-30 | Connection settings use generic `DB_*` names in `private/.env` (template `.env.example`); same names in Colab Secrets | One naming scheme across environments; portable connection (SQL stays PostgreSQL) |
| 2026-11-30 | All 24 files loaded fresh into schema `raw`; v1 table (2025 only) not reused | One load method for both years — the 2024 stability check needs both years loaded the same way |
| 2026-11-30 | Raw load = local `COPY`, one file per run, all-or-nothing, logged in `raw.load_log` | Simple, re-runnable, reconcilable; v1 Colab row inserts were slow and needed an open firewall |
| 2026-11-30 | v1 tables (`public`, `stg`) kept untouched alongside v2 | 32 GiB storage fits both; v1 stays available as before/after evidence and a 2025 cross-check |
| 2026-11-30 | Prepare closed: 24/24 files, 11,413,562 rows = R1 | Exit criterion "raw row count recorded per month" met (`raw.load_log`, data_notes §8) |
| 2026-11-30 | Prepare signed off: source and licence verified by analyst; O4 closed ($0, 12-month free offer) | MASTER_PLAN §7.1 — analyst owns source & licence facts |
| 2026-11-30 | E-scooters out of scope: 144,337 trips (1.3%) excluded, counted as a Process rule | Case is a bike-share company; scooters have ~47–49% blank stations, which would distort the station (H2) test |
| 2026-11-30 | Valid trip length: ≥ 1 min and ≤ 24 h (1,440 min), boundaries included | < 1 min = false starts / re-docks (incl. 256 negative, 496 zero); > 24 h = likely lost or unreturned bikes, not marketable rides. Note: > 24 h is 82% casual — effect reported in cleaning log |
| 2026-11-30 | Cleaning rules C1–C7 approved (scooters, duplicates, 1 min–24 h, typing, month by start, station name as key, blank stations kept + flagged); excluded rows kept in `clean.trips_all` with reason | Every removal counted once and inspectable; H1/H3 not biased by dropping station-less trips |
| 2026-11-30 | Layout raw / ref / clean: raw never changed; analyst decisions stored as data in `ref`; clean rebuilt from both. All schemas created up front by setup | Every correction traceable to a dated decision; reusable without code changes |
| 2026-11-30 | C8: exclude trips at operational stations listed in `ref.station_map` (5 depots/warehouses). Temporary docks kept, none merged (no permanent match / 448 m > 200 m rule) | Evidence-based; keyword matches only flagged for review, never auto-excluded ("Mobile Ave" false positive) |
| 2026-11-30 | Time rule: trip times = Chicago local, never converted; audit times = timestamptz shown in Australia/Melbourne (`DB_TIMEZONE`) | Hypotheses are about Chicago riders' hours; audit trail readable in the analyst's zone |
| 2026-11-30 | Duplicate guards: official file names only; loader replaces a file's rows; UNIQUE (src_file, ride_id) in the database | Accidental repeat loads or manual inserts cannot create duplicates |
| 2026-11-30 | H2 definition fixed before analysis: 50 busiest stations in 2025 by all clean trips at either end, filtered to member share ≥ 70%; tested on 2025 casual trips (2024 = stability check) | "Top 50 by volume" was ambiguous — each reading gives a different list; fixed before data to prevent drift |
| 2026-11-30 | 2024 kept but capped: one stability table (H1–H3 metrics, held / shifted); all hypothesis tests on 2025. Stakeholder [A] items reworded as analyst proposals | Objective needs one year; 2024 adds confidence for a first campaign at low cost. Moreno is fictional — sign-off cannot happen, so wording states it honestly |
| 2026-11-29 | Levels renamed Describe / Segment / Decide (was Junior / Mid / Senior) | Labels describe the work, not a rank; consistent with Role |
| 2026-11-29 | Role: Data Analyst working at a senior standard (not a 'Senior' title) | Shows senior thinking without overclaiming seniority |
| 2026-11-29 | v1 reused as reference only (charter, hypotheses H1–H5, stakeholder matrix, cleaning view); no v1 code or infrastructure ported | Keep v1's thinking, drop its complexity |
| 2026-11-29 | AI shown as analyst workflow | Demonstrate directing and verifying AI, not just using it |
| 2026-11-29 | 2025 primary, 2024 stability check only | Starter script stacks two periods to teach schema reconciliation, not to require a full YoY analysis; one stability check adds credibility without doubling scope |
| 2026-11-29 | Restart on `v2-junior-to-senior-ai`; v1 archived | v1 over-engineered; framing unclear |

## 9. Definition of Done (whole project)
- [ ] The Answer (Section 1) is filled with verified numbers
- [ ] 2-minute test: a stranger can restate question, answer, recommendation from the README
- [ ] 20-minute test: any dashboard number traces to a SQL file
- [ ] README answers the business question in the first 5 lines
- [x] Dashboard live on Tableau Public
- [x] Raw→clean reconciliation published ([data_notes §9](data_notes.md): raw = removed + kept, total and per rider type)
- [ ] All three levels published
- [x] AI log has ≥ 10 entries, ≥ 3 caught errors (29 rows, 14 caught)
- [x] 2024 stability check published (analysis_results §3 + the dashboard Scorecard)
- [ ] I've presented it out loud in ≤ 5 minutes to one real person and taken feedback

## 10. Alignment Check (run before every commit)
1. Which Section 4 level / Section 5 phase does this serve? (none → don't commit it)
2. Does it break a Section 2 guardrail?
3. Did AI touch it? → `ai_log.md` entry added.
4. No secrets or personal details in this commit (Section 7.3).
5. Is the commit message specific (`process: add duplicate ride_id rule`, not `update`)?

## 11. Post-Completion (career outcome)
Within 2 weeks of done: one LinkedIn post leading with The Answer; feedback from 3 working analysts; used in ≥ 5 applications.
