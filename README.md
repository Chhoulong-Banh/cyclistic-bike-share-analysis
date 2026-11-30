# Cyclistic Bike-Share: From Usage Patterns to Conversion Targets | AI-Augmented Workflow

**Where and when do casual riders already ride like members — so marketing knows where to focus first?**

## The Answer
_To be filled with verified numbers on completion (see plan, Section 1)._

> **Plan:** [`docs/MASTER_PLAN.md`](docs/MASTER_PLAN.md) is the source of truth.
> **Data:** Divvy trips Jan–Dec 2025 (primary), Jan–Dec 2024 (stability check only).
>
> Status: 🚧 Restarted from scratch. The original guided-capstone work is preserved on branch `archive/v1-guided-junior`.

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
| 3. Recommend | Which segments are the strongest conversion targets for Moreno, and how could she test them? | Size × reachability ranking, test design, data Cyclistic needs to measure conversion |

## AI-Augmented Analyst Workflow
AI is used as a working tool at every phase — directed and verified by the analyst (see [plan §7](docs/MASTER_PLAN.md#7-ai-augmented-analyst-workflow)). Every material AI-assisted step is logged in [`ai_log.md`](ai_log.md): the task, the output, how it was checked, issues found, and time saved.

## Environment
Work runs **locally** (VS Code + Python) against **Azure PostgreSQL**. A **Colab** notebook is the public viewer at the Share stage; it uses exported results and a small sample, with no live database connection ([plan §3.1](docs/MASTER_PLAN.md#31-working-environment--local-vs-hybrid)). Raw data is not republished — download it from the [official Divvy source](https://divvy-tripdata.s3.amazonaws.com/index.html). Setup steps: [`docs/SETUP.md`](docs/SETUP.md).

## Structure (to be built)
- `docs/` — charter, decisions, data notes, raw-check results
- `scripts/` — raw checks and database connection
- `sql/` — numbered PostgreSQL files, run in order
- `notebooks/` — single analysis / viewer notebook
- `dashboard/` — Tableau Public links and screenshots
