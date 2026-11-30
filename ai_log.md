# AI Usage Log

> Ask rows are DRAFT — review wording and fill "Time saved/lost".

| # | Date | Phase | Task | AI output (summary) | How I verified | Issue found | Time saved/lost |
|---|---|---|---|---|---|---|---|
| 1 | 2026-11-30 | Ask | Challenge the North Star question | Flagged "Should Cyclistic invest…?" as an executive decision, outside my role | Checked against stakeholder roles in case brief | My framing overreached; reframed to usage differences → conversion targets | __ |
| 2 | 2026-11-30 | Ask | Check unit of analysis | Data has no rider identifier (`ride_id` = one trip, not one person) → shares must be of trips, not riders; "repeat routes" untestable | Checked 13-column schema: `ride_id` is a unique trip key; Phase 0 baseline: "individual riders cannot be tracked" | Original wording implied people-level results | __ |
| 3 | 2026-11-30 | Ask | Stress-test hypotheses | Recommended dropping v1 H4 (overlaps H1, distorted by pricing) and moving H5 to "data Cyclistic needs" | Each checked against decision test: does it change Moreno's where/when? | Two of five hypotheses did not drive a decision | __ |
| 4 | 2026-11-30 | Ask | List hidden assumptions | Member-like behaviour ≠ intent to convert; $ value not defensible from trip data | Reviewed against data limits; added as [A] in charter | Answer sentence promised a $ figure the data cannot support | __ |
| 5 | 2026-11-30 | Ask | Review my pre-data hypothesis guesses | Pointed out H3 guesses contradicted H3 itself (below calendar baseline) | Recomputed baselines by hand: weekend days 2/7, Jun–Aug 3/12 | Guesses not anchored to a "no-difference" baseline | __ |
| 6 | 2026-11-30 | Prepare | Draft DB connection script (`scripts/db.py`) | Generic `DB_*` env loader + SQLAlchemy engine | User asked about quoting `.env` values; re-tested parser with dummy values | **AI wrong:** parser treated `#` as a comment → a password containing `#` would be silently truncated. Fixed: quoted values kept whole | __ |
| 7 | 2026-11-30 | Prepare | Draft R1–R10 raw-check script | DuckDB script + results file | Key findings re-checked with separate queries (R3 duplicates, R9 ID re-coding); summary arithmetic recomputed | Not yet re-run by me in VS Code | __ |
| 8 | 2026-11-30 | Prepare | Draft raw loader (`sql/01_load.sql`, `scripts/02_load_raw.py`) | One-file-per-run COPY loader, all-or-nothing, load log | Tested on a throwaway local Postgres with synthetic data: re-run safe, bad header rejected, mid-file failure kept the earlier load intact | None in test. Real data: 24/24 files, 11,413,562 rows = R1 (user run) | __ |
| 9 | 2026-11-30 | Prepare | Write OS-specific setup guide | Windows/macOS command blocks | User asked for OS split; reviewed commands | Found PowerShell `echo >>` can write an exclude file git cannot read (affected own v1/policy instruction) → switched to `Add-Content` + check step | __ |
| 10 | 2026-11-30 | Prepare | Review loader for a from-scratch setup | Added `00_setup_db.py` + loader pre-flight check | Tested on empty DB: loader-before-setup, user without CREATE, setup twice, then load | **AI wrong:** loader assumed tables existed and setup relied on a manual SQL paste; no step for creating a database. Caught by user | __ |

**AI-wrong-and-caught count:** 2 (rows 6, 10). Target ≥ 3 across project.
