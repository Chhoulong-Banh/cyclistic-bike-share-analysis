# Cyclistic Bike-Share: Senior-Standard Analysis | AI-Augmented Workflow

> **Plan:** [`docs/MASTER_PLAN.md`](docs/MASTER_PLAN.md) is the source of truth.
> **Data:** Divvy trips Jan–Dec 2025 (primary), Jan–Dec 2024 (stability check only).
>
> Status: 🚧 Restarted from scratch. The original guided-capstone work is preserved on branch `archive/v1-guided-junior`.

## Role
**Data Analyst, Cyclistic marketing analytics — working at a senior standard.**
Case role: junior. Reports to Lily Moreno (Director of Marketing). Audience: Cyclistic executive team.
Senior standard = ownership of problem framing, rigour, uncertainty, and decision support — not more analysis.

## The Answer
_To be filled with verified numbers on completion (see plan, Section 1)._

## The challenge
One dataset, three levels of the same business question:

| Level | Question | Evidence |
|---|---|---|
| 1. Describe | How do casual riders and annual members ride differently? | Clean, reconciled pipeline; correct descriptive analysis |
| 2. Segment | Which casual riders already behave like members, and how many are there? | Behavioural segmentation and segment sizing |
| 3. Decide | Is converting casuals the right goal, and what is it worth? | Assumption-labelled value scenarios, stated limitations, campaign test design |

## AI-Augmented Analyst Workflow
AI is used as a working tool at every phase — directed and verified by the analyst (see [plan §7](docs/MASTER_PLAN.md#7-ai-augmented-analyst-workflow)). Every material AI-assisted step is logged in [`ai_log.md`](ai_log.md): the task, the output, how it was checked, issues found, and time saved.

## Structure (to be built)
- `docs/` — charter, assumptions, decisions
- `sql/` — numbered PostgreSQL files, run in order
- `notebooks/` — single analysis notebook
- `dashboard/` — Tableau Public links and screenshots
