# AI Usage Log

> Ask rows are DRAFT — review wording and fill "Time saved/lost".

| # | Date | Phase | Task | AI output (summary) | How I verified | Issue found | Time saved/lost |
|---|---|---|---|---|---|---|---|
| 1 | 2026-11-30 | Ask | Challenge the North Star question | Flagged "Should Cyclistic invest…?" as an executive decision, outside my role | Checked against stakeholder roles in case brief | My framing overreached; reframed to usage differences → conversion targets | __ |
| 2 | 2026-11-30 | Ask | Check unit of analysis | Data has no rider identifier (`ride_id` = one trip, not one person) → shares must be of trips, not riders; "repeat routes" untestable | Checked 13-column schema: `ride_id` is a unique trip key; Phase 0 baseline: "individual riders cannot be tracked" | Original wording implied people-level results | __ |
| 3 | 2026-11-30 | Ask | Stress-test hypotheses | Recommended dropping v1 H4 (overlaps H1, distorted by pricing) and moving H5 to "data Cyclistic needs" | Each checked against decision test: does it change Moreno's where/when? | Two of five hypotheses did not drive a decision | __ |
| 4 | 2026-11-30 | Ask | List hidden assumptions | Member-like behaviour ≠ intent to convert; $ value not defensible from trip data | Reviewed against data limits; added as [A] in charter | Answer sentence promised a $ figure the data cannot support | __ |
| 5 | 2026-11-30 | Ask | Review my pre-data hypothesis guesses | Pointed out H3 guesses contradicted H3 itself (below calendar baseline) | Recomputed baselines by hand: weekend days 2/7, Jun–Aug 3/12 | Guesses not anchored to a "no-difference" baseline | __ |

**AI-wrong-and-caught count:** 0 so far — all Ask entries are AI challenging me. Target ≥ 3 across project.
