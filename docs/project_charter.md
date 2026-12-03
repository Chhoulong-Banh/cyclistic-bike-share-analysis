# Project Charter — Cyclistic Bike-Share

Status: **Approved 2026-11-30** · last amended 2026-12-03 (test year = 2025, H2 counting rule, wording, Level 3 criterion v2 — hypothesis thresholds unchanged since approval; Level 3 thresholds added 2026-12-03, before any Level 3 data was scored) · Changes only via a Decision Log row · Plan: [`MASTER_PLAN.md`](MASTER_PLAN.md) §1, §4
Tags: **[E]** case brief / evidence · **[A]** assumption, needs approval · **[U]** unknown

## 1. Business task
Show Lily Moreno how annual members and casual riders use Cyclistic bikes differently, and which differences point to the strongest conversion targets — so she can choose where and when to focus her first conversion campaign and test whether it works.

## 2. Background
| Fact | Tag |
|---|---|
| Cyclistic: Chicago bike-share, launched 2016 | [E] |
| Casual = single-ride or full-day pass; member = annual membership | [E] |
| Finance concluded annual members are more profitable than casual riders | [E] (not verifiable with this data) |
| Moreno believes growing members is key to future growth; goal is converting casuals, not finding new customers | [E] |
| My assigned question is Q1 (usage differences); Q2 (why buy) and Q3 (digital media) belong to others | [E] |

## 3. Stakeholders
| Who | Role | Needs from me |
|---|---|---|
| Lily Moreno, Director of Marketing | Owns strategy; my manager | Evidence + ranked recommendation |
| Cyclistic executive team | Approves the programme; detail-oriented | Clear findings, compelling visuals, honest limits |
| Marketing analytics team | Peers | Reproducible SQL/notebook |

## 4. Deliverables
1. Clean, reconciled 2025 dataset (raw → clean counts)
2. Level 1 usage comparison + dashboard page 1
3. Level 2 member-like casual trip segments + dashboard page 2
4. Level 3 recommendation: non-overlapping segments scored on size and reachability, shown separately (criterion v2, MASTER_PLAN §8), test design, data Cyclistic needs
5. Final report (≤ 1,500 words) + README with The Answer

## 5. Success criteria
**Project success (I measure):**
| Metric | Target |
|---|---|
| Reconciliation | raw rows = clean rows + Σ exclusions, 0 unexplained |
| Traceability | 100% of report/dashboard numbers trace to a SQL file |
| Actionability | ≥ 1 segment with size (% casual trips), where (stations), when (day/hour), test + success metric |
| Stability | One table: H1–H3 metrics for 2024 beside 2025, each marked held / shifted, with one line of interpretation |

**Business success (Moreno's campaign, not measured here):** casual → member conversion rate, test group vs control. [A] Cyclistic can measure this; trip data cannot.

## 6. Hypotheses (written before data; each will be confirmed or rejected)
Test: each must change what Moreno does — **where** or **when** to focus.
| # | Expectation | Confirmed if — [A] proposed by analyst | If true → Moreno | Feeds |
|---|---|---|---|---|
| H1 When | Casual trips concentrate in weekday 07:00–09:00 / 16:00–18:00 (check: also short?) | ≥ 20% of casual trips | Times offers to commute hours | L2 segment, reachability |
| H2 Where | Casual trips start/end at member-dense stations — of the 50 busiest stations in 2025 (all clean trips, counted at either end), those with member share ≥ 70% | ≥ 15% of 2025 casual trips start or end at one of them | Targets those stations | L2 segment, reachability |
| H3 Filter + timing | Casual trips skew to weekends, summer (Jun–Aug) and longer durations | Weekend ≥ 33% and ≥ 10 pts above members; Jun–Aug ≥ 30% and ≥ 10 pts above members; casual median ≥ 5 min longer than member | Avoids low-intent leisure trips; picks launch season | L1; L3 timing |

*Thresholds are proposed decision rules, set before the data was seen to prevent moving goalposts. Any change after data review goes in the Decision Log.*
*Tested on **2025** trips. 2024 is used only for the stability table (§5), not to confirm or reject a hypothesis.*
*Moreno is a case-study stakeholder: in a real engagement these thresholds would be confirmed with the marketing director before analysis.*

Dropped: v1 H4 (duration) — overlaps H1, not reachable, distorted by pricing → kept as check inside H1. v1 H5 (casual spend vs price) needs rider IDs → "data Cyclistic needs" (L3).

## 7. Timeline (plan §5, ~10 hrs/week)
| Week | Milestone |
|---|---|
| 1 | Ask done (this charter) |
| 1–3 | Prepare + Process: R1–R10, clean table, reconciliation |
| 4 | **Publish 1:** Level 1 |
| 5 | **Publish 2:** Level 2 |
| 6 | **Publish 3:** Level 3 + final report |

## 8. Scope
**In:** 2025 Divvy trips (primary — all hypothesis tests), 2024 (stability check only: one table of H1–H3 metrics), 13 provided columns.
**Out:** e-scooter trips (case is bike share; excluded and counted in Process); revenue or $ value; rider-level counts; why riders buy (Q2); digital media (Q3); external data (weather, demographics); running the campaign.

## 9. Limitations & risks
| Item | Type | Mitigation |
|---|---|---|
| No rider IDs → trip share ≠ people share | Limitation [E] | Report trips only; list data Cyclistic needs |
| Member-like behaviour = intent to convert (frequent casual commuters may still not buy: price, visitors, other schemes) | Assumption [A] | State in findings; confirm via Q2 research or the proposed test |
| Marketing channels (station ads, app offers) assumed available | Assumption [A] | Stated as assumption; would be confirmed with the director in a real engagement |
| Station nulls, mostly e-bikes (~33% of e-bike trips) | Limitation [E] (R8) | H2 and reachability measured on trips with stations; coverage stated |
| 2024 vs 2025 not like-for-like: e-bike share, pricing and stations may have changed | Limitation [A] | Stability table reports held / shifted only; differences not over-interpreted |
| Azure cost for ~11M rows (O4) | Risk | Closed: B1ms, 32 GiB fits; currently $0 under the 12-month free offer. Watch the offer end date; fallback: local PostgreSQL |
| Colab → Azure connection (O3) | Risk | Deferred to Share; default none — viewer notebook uses exports + sample (plan §3.1) |
| Over-planning delays data work | Risk | No new planning docs until R1–R10 run |

All assumptions also live in the decision & assumptions log (single home; this table only lists the ones that shape scope).

## 10. Approval
| Item | Status |
|---|---|
| Charter reviewed by me | ☑ 2026-11-30 |
| [A] items — proposed by analyst; in a real engagement, confirmed with the marketing director before analysis | Conversion measurable by Cyclistic; marketing channels exist; H1–H3 thresholds (§6) |

## 11. Glossary (terms used above)
| Term | Meaning |
|---|---|
| [E] / [A] / [U] | Evidence (case brief or measured) / Assumption, needs approval / Unknown |
| L1 / L2 / L3 | Analysis levels: 1 Describe (usage differences), 2 Segment (member-like casual trips), 3 Recommend (ranked targets + test) |
| Q1 / Q2 / Q3 | Case questions: Q1 how members and casuals ride differently (this project); Q2 why casuals would buy; Q3 digital media |
| R1–R10 | Raw-data checks run before cleaning, changing nothing: row counts, columns, duplicate/null `ride_id`, timestamps, category values, durations, daylight saving, station/coordinate nulls (R8), station name↔ID, month edges |
| O3 / O4 | Open items: Colab → Azure connection (deferred to Share, default none); Azure storage/cost (closed — free offer) |
| The Answer | The one-sentence result in `MASTER_PLAN.md` §1, filled with verified numbers at the end |
| Trip | One row of Divvy data. The unit of analysis — never a rider |
| Member-like casual trip | A casual trip matching member patterns (commute hours, member-dense stations); exact rules set in L2 |
| Member-dense station | A station where members make up a high share of trips; threshold set in L2 |
| Reachability | Whether Cyclistic could put a message in front of a segment's riders through a channel it controls. Not observable in trip data, so scored from proxies [A]: stability 2024→2025 and a named channel, after a tourist-share gate (criterion v2) |
| Size and reachability | L3 ranking: non-overlapping segment size (% of casual trips) and reachability, shown side by side, never combined |
| Test group / control | Riders who get the campaign vs similar riders who don't; the difference in conversion is the effect |

