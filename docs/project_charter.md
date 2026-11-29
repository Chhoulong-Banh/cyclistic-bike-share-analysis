# Project Charter — Cyclistic Bike-Share

Status: **DRAFT for review** · Date: 2026-11-30 · Plan: [`MASTER_PLAN.md`](MASTER_PLAN.md) §1, §4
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
4. Level 3 recommendation: segments ranked by size × reachability, test design, data Cyclistic needs
5. Final report (≤ 1,500 words) + README with The Answer

## 5. Success criteria (for this project)
- The Answer (plan §1) filled with verified numbers
- Every number traces to SQL; raw → clean reconciles
- Moreno can act on the recommendation: a target, where/when, and how to test it
- 2024 stability check stated

**Business success metric (for Moreno's campaign, not measured here):** casual → member conversion rate in the test group vs control. [A] Cyclistic can measure this; trip data cannot.

## 6. Scope
**In:** 2025 Divvy trips (primary), 2024 (stability check), 13 provided columns.
**Out:** revenue or $ value; rider-level counts; why riders buy (Q2); digital media (Q3); external data (weather, demographics); running the campaign.

## 7. Key limitations
- No rider IDs → share of trips ≠ share of people. [E]
- Reachability by marketing channel (station ads, app offers) assumed available. [A] Moreno to confirm
- Station fields have nulls, mostly e-bikes; size unknown until R8. [U]

## 8. Approval
| Item | Status |
|---|---|
| Charter reviewed by me | ☐ |
| [A] items to raise with Moreno | Conversion measurable by Cyclistic; marketing channels exist |
