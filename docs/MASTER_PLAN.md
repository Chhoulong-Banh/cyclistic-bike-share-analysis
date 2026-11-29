# Master Plan — Cyclistic: Junior → Senior Analyst Challenge (AI-Assisted)

> This file is the single source of truth. If work doesn't trace to a line here, it doesn't get built.
> Change this plan deliberately (commit message starts with `plan:`), never silently.

## 1. North Star
**Business question:** Should Cyclistic invest marketing budget in converting casual riders to annual members — and if so, which casual riders, and how would we know it worked?

**The Answer (top-level definition of done):** the project is complete only when this sentence can be filled with real, verified numbers and sits at the top of the README:
> *"~X% of 2025 casual trips already follow member-like patterns (weekday, commute hours, repeat routes); this segment is the first conversion target, worth roughly $A–$B/yr under stated assumptions, validated by a [test design] measuring [metric]. Patterns held in 2024."*

**Portfolio goal:** A reviewer understands the project in 2 minutes (README), sees a credible insight in 5 (dashboard), and can verify the rigour in 20 (SQL, notebook, AI log).

## 2. Scope Guardrails (the anti-v1 rules)
1. **Data:** Jan–Dec 2025 is the primary analysis year. Jan–Dec 2024 is used for exactly one purpose: a year-over-year stability check (do the L1 patterns and L2 segment size hold?). No other external data except published Divvy pricing (for Level 3 assumptions).
2. **One tool, one job.** No tool appears just to be on the list.
3. **Size caps:** pipeline ≤ 1 notebook + ≤ 6 SQL files; dashboard ≤ 2 pages; final report ≤ 1,500 words.
4. **No frameworks/config systems.** No schema-config JSON, no generic pipeline engine. Plain, readable code beats reusable code here.
5. **Finish before deepening.** Level 1 is published before Level 2 starts; Level 2 before Level 3.
6. **Everything defensible live.** If I can't explain it without notes, it's cut.

## 3. Tool Roles
| Tool | Job | Not used for |
|---|---|---|
| PostgreSQL (Azure) | Load raw data, cleaning rules, all aggregations | Charts |
| Python (Colab) | Download/combine files, validation checks, segmentation, Level 3 scenario model | Repeating SQL work |
| Tableau Public | Stakeholder dashboard | Analysis |
| Google Sheets | Assumptions table + sensitivity inputs for Level 3 | Raw data |
| Google Docs / README | Final report | — |
| AI (Claude/Gemini) | Drafting code, reviewing logic, critiquing writing | Final judgement, unverified numbers |

## 4. The Three Levels
| Level | Question | Deliverable | Done when |
|---|---|---|---|
| **1 Junior** | How do casuals and members ride differently? | Clean dataset, 4–6 core metrics, dashboard page 1 | Row counts reconcile raw→clean; every exclusion counted and justified |
| **2 Mid** | Which casuals already ride like members, and how many? | Rule-based segmentation of casual trips (e.g. weekday commute-hour, repeat routes) | Segment definitions written in plain English; size + share stated |
| **3 Senior** | Is conversion the right goal, what's it worth, how do we test it? | Value scenarios (low/base/high), limitations, A/B or geo test design | Every assumption labelled & sourced; recommendation includes a success metric |

**Known limitation to state up front:** no rider IDs → individual conversion cannot be observed. Level 2/3 estimate around this; they don't pretend otherwise.

## 5. Phases & Milestones (~10 hrs/week)
| Wk | Phase | Output | Exit criteria |
|---|---|---|---|
| 1 | Ask | `docs/project_charter.md` (1 page): question, stakeholders, success metrics, out-of-scope | Fits on one page; reviewed |
| 1–2 | Prepare | Data downloaded, loaded to Postgres, `docs/data_notes.md` (source, licence, ROCCC, limitations) | Raw row count recorded per month |
| 2–3 | Process | `sql/01_clean.sql`, cleaning log table | Reconciliation table: raw → each rule → clean |
| 3–4 | Analyse L1 + Share L1 | Metrics SQL, dashboard page 1, README v1 | **Publish milestone 1** |
| 5 | Analyse L2 | Segmentation notebook section, dashboard page 2 | **Publish milestone 2** |
| 6 | L3 + Act | Assumptions sheet, scenario model, test design, final report | **Publish milestone 3** |

## 6. Repo Structure
```
README.md            # 2-minute summary: question, answer, 3 findings, links
docs/                # MASTER_PLAN, project_charter, data_notes, final_report
sql/                 # 01_load, 02_clean, 03_metrics, 04_segments (numbered, run in order)
notebooks/           # analysis.ipynb (single notebook)
dashboard/           # Tableau link + screenshots
ai_log.md            # every material AI use (summarised, public)
prompts/             # reusable prompt templates by phase (public)
private/             # transcripts, secrets, drafts — git-ignored, never pushed
```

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
| Act | Stress-test recommendation, draft test design | Final call & assumptions |

### 7.2 Rules
- Log every material use in `ai_log.md`: task → output → how verified → issue found → time saved.
- Never accept an AI number without recomputing it from the data.
- Target ≥ 3 logged cases where AI was wrong and I caught it.
- Report closes with: "Where AI helped, where it failed, what I'd do differently."

### 7.3 Public vs Private (hard line)
**Default is private.** Something becomes public only by being deliberately rewritten into a public file.

| PUBLIC — committed to repo | PRIVATE — `private/` folder, git-ignored, never pushed |
|---|---|
| `prompts/` — cleaned, reusable prompt templates by phase | Raw chat transcripts and exports |
| `ai_log.md` — summarised entries (task, check, issue, outcome) | Credentials, connection strings, server/host names, IPs, Azure resource IDs |
| Before/after code examples (sanitised) | Personal info (email, account names, location) and screenshots showing it |
| Methods, verification steps, lessons learned | Anything from employers, courses' paid materials, or other people's private work |
| Divvy-derived aggregates (public licence) | Unreviewed AI output and drafts |

**Pre-push check:** before every push, scan staged files for secrets/hostnames (`git diff --cached | grep -iE "password|secret|key|token|postgres\.database\.azure|@"`). Any hit → move to `private/` or redact.

## 8. Decision Log
| Date | Decision | Why |
|---|---|---|
| 2026-11-29 | AI shown as analyst workflow; default-private split | Demonstrate directing/verifying AI without exposing confidential material |
| 2026-11-29 | 2025 primary, 2024 stability check only | Starter script stacks two periods to teach schema reconciliation, not to require a full YoY analysis; one stability check adds credibility without doubling scope |
| 2026-11-29 | Restart on `v2-junior-to-senior-ai`; v1 archived | v1 over-engineered; framing unclear |

## 9. Definition of Done (whole project)
- [ ] The Answer (Section 1) is filled with verified numbers
- [ ] 2-minute test: a stranger can restate question, answer, recommendation from the README
- [ ] 20-minute test: any dashboard number traces to a SQL file
- [ ] README answers the business question in the first 5 lines
- [ ] Dashboard live on Tableau Public
- [ ] Raw→clean reconciliation published
- [ ] All three levels published
- [ ] AI log has ≥ 10 entries, ≥ 3 caught errors
- [ ] 2024 stability check published
- [ ] I've presented it out loud in ≤ 5 minutes to one real person and taken feedback

## 10. Alignment Check (run before every commit)
1. Which Section 4 level / Section 5 phase does this serve? (none → don't commit it)
2. Does it break a Section 2 guardrail?
3. Did AI touch it? → `ai_log.md` entry added.
4. Is anything private (Section 7.3)? → not in this commit.
5. Is the commit message specific (`process: add duplicate ride_id rule`, not `update`)?

## 11. Post-Completion (career outcome)
Within 2 weeks of done: one LinkedIn post leading with The Answer; feedback from 3 working analysts; used in ≥ 5 applications.
