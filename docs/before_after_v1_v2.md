# Before / After — v1 vs v2 (Prepare)

The same task, done twice. v1 = guided capstone (branch `archive/v1-guided-junior`). v2 = this project.
Shows how directing and verifying AI changed the method, not just the result.

## Raw data load
| | v1 | v2 |
|---|---|---|
| Where it ran | Colab, reading CSVs from Google Drive | Local machine (VS Code) |
| Load method | Row inserts from Python over the network | PostgreSQL `COPY`, one file per run |
| Scope | 2025 only | 2024 + 2025, same method for both years |
| Raw kept raw? | Pipeline had type rules and a quarantine schema (per v1 config files) | All columns as text; no row changed or removed |
| Re-run safe? | Not designed for it | Yes — each file all-or-nothing; reload replaces, never duplicates |
| Proof of completeness | — | 24/24 files; 11,413,562 rows = raw-check count (R1) |
| Network access | Database had to accept connections from Colab's changing addresses | Opened only for the load window, then restricted to one address |
| Credentials | Two methods (Colab Secrets + uploaded JSON) and two naming schemes | One `DB_*` scheme in a git-ignored file / Colab Secrets |

## Checks before cleaning
| | v1 | v2 |
|---|---|---|
| Raw checks | Profiling inside the pipeline | 10 documented checks (R1–R10), read-only, results published as counts |
| Findings that change the analysis | — | 33% of e-bike trips have no station (limits station analysis); 2025 station IDs re-coded (use names); duplicate trips at a 2024 file boundary (filing rule changed) |

## Where AI helped and where it was wrong
| AI helped | AI was wrong (caught) |
|---|---|
| Designed R1–R10 and the load stress test | `.env` parser cut passwords at `#` (caught by asking how to quote values) |
| Spotted the licence limit on republishing raw data | Loader assumed tables existed; setup had no "empty database" path (caught by a from-scratch review) |

Details: [`ai_log.md`](../ai_log.md) rows 6–10 · decisions: [`MASTER_PLAN.md` Decision Log](MASTER_PLAN.md#8-decision-log).
