# Analysis Results — Cyclistic Case Study

Status: **Level 1 recorded** · Level 2, Level 3 and the 2024 stability table to come
Tags: **[E]** number from a saved query · **[A]** analyst interpretation

**Rules for every number in this file**
- Each number comes from the saved query named in its section, with the run date. Numbers worked out by hand or in a chat are never recorded here (Evidence rule, `docs/CODING_STANDARDS.md`).
- **Trips, not riders.** "Casual" figures are shares of **valid 2025 casual bike trips** (cleaning removed 5.7% of casual vs 2.7% of member trips — `docs/data_notes.md` §9).
- Times are Chicago local; hour, weekday and month come from the trip's start.
- Hypotheses and thresholds are in `docs/project_charter.md` §6 and were fixed before the data. Verdicts are recorded here, never written back into the charter.

---

## 1. Level 1 — How do casual riders and members ride differently? (2025)

Source: [`sql/04_analyse_l1.sql`](../sql/04_analyse_l1.sql) · run 2026-12-01 on Azure PostgreSQL 18.6 · built-in checks 3a–3d passed (summary = all 10,983,564 clean trips, medians verified).
Dashboard data: [`exports/`](../exports/) via [`scripts/04_export_l1.py`](../scripts/04_export_l1.py), exported 2026-12-01 (40,394 + 28 rows; recomputing §1.1 from the CSVs gives the same values).
Dashboard: [Tableau Public — Level 1](https://public.tableau.com/app/profile/chhoulong.banh/viz/Cyclistic-Level1Howcasualridersandmembersride2025/Level1-Casualvsmember) (v2, 2026-12-01; check values match §1.2).

### 1.1 H3 verdict — not confirmed (2 of 3 parts pass) [E]
| Part | Casual | Member | Gap | Rule (charter §6) | Result |
|---|---:|---:|---:|---|---|
| Weekend share | 37.2% | 23.4% | 13.8 pts | casual ≥ 33% and gap ≥ 10 pts | **PASS** |
| Jun–Aug share | 47.5% | 36.0% | 11.6 pts | casual ≥ 30% and gap ≥ 10 pts | **PASS** |
| Median ride length | 11.89 min | 8.74 min | 3.15 min | casual median ≥ member + 5 min | **FAIL** |

H3 needed all three parts. The duration threshold stays as set before the data; the result is recorded as a FAIL, not re-scored.

### 1.2 Core metrics [E]

**M1 — Trip volume**
| Rider type | 2025 trips | Share of all 2025 trips |
|---|---:|---:|
| Casual | 1,915,756 | 35.5% |
| Member | 3,484,067 | 64.5% |

**M2 — Ride length (minutes): median, with middle 50% (p25–p75)**
| Slice | Casual median | Member median | Casual p25–p75 | Member p25–p75 |
|---|---:|---:|---|---|
| All trips | 11.89 | 8.74 | 6.82–21.68 | 5.21–14.67 |
| Weekday | 10.92 | 8.57 | 6.39–19.66 | 5.15–14.26 |
| Weekend | 13.81 | 9.35 | 7.78–25.16 | 5.44–16.11 |
| Winter (Dec–Feb) | 7.40 | 7.11 | 4.70–12.40 | 4.43–11.75 |
| Spring (Mar–May) | 11.40 | 8.28 | 6.49–21.27 | 4.91–13.96 |
| Summer (Jun–Aug) | 13.27 | 9.60 | 7.67–23.82 | 5.73–15.96 |
| Autumn (Sep–Nov) | 10.93 | 8.69 | 6.37–19.80 | 5.21–14.59 |

**M3 — Day of week (% of each rider type's trips)**
| | Sun | Mon | Tue | Wed | Thu | Fri | Sat |
|---|---:|---:|---:|---:|---:|---:|---:|
| Casual | 16.5 | 11.4 | 11.3 | 11.1 | 12.9 | 16.0 | 20.6 |
| Member | 10.7 | 14.2 | 15.9 | 15.5 | 16.2 | 14.9 | 12.6 |

**M4 — Month (% of each rider type's trips)**
| | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Casual | 1.2 | 1.4 | 4.3 | 5.5 | 9.2 | 14.5 | 16.1 | 16.9 | 13.3 | 11.2 | 4.9 | 1.4 |
| Member | 3.2 | 3.5 | 6.0 | 7.4 | 9.0 | 10.9 | 12.4 | 12.7 | 12.7 | 11.9 | 7.2 | 3.1 |

**M5 — Start hour (% of that group's trips; each column sums to 100)**
| Hour | Casual weekday | Member weekday | Casual weekend | Member weekend |
|---:|---:|---:|---:|---:|
| 0 | 1.4 | 0.6 | 2.8 | 2.0 |
| 1 | 0.8 | 0.3 | 2.0 | 1.3 |
| 2 | 0.5 | 0.2 | 1.3 | 0.9 |
| 3 | 0.3 | 0.1 | 0.7 | 0.5 |
| 4 | 0.3 | 0.2 | 0.4 | 0.3 |
| 5 | 0.7 | 1.1 | 0.4 | 0.5 |
| 6 | 1.7 | 3.4 | 0.7 | 1.1 |
| 7 | 3.2 | 6.7 | 1.3 | 2.0 |
| 8 | 4.3 | 8.4 | 2.3 | 3.5 |
| 9 | 3.4 | 4.6 | 3.9 | 5.1 |
| 10 | 3.5 | 3.3 | 5.7 | 6.6 |
| 11 | 4.5 | 3.9 | 7.2 | 7.5 |
| 12 | 5.5 | 4.6 | 8.1 | 7.8 |
| 13 | 5.6 | 4.5 | 8.3 | 7.7 |
| 14 | 6.0 | 4.6 | 8.6 | 7.8 |
| 15 | 7.1 | 6.4 | 8.8 | 7.8 |
| 16 | 9.1 | 9.9 | 8.2 | 7.7 |
| 17 | 11.0 | 11.9 | 7.1 | 7.2 |
| 18 | 9.4 | 8.8 | 6.1 | 6.6 |
| 19 | 6.9 | 6.0 | 4.6 | 5.0 |
| 20 | 5.0 | 4.1 | 3.4 | 3.7 |
| 21 | 4.2 | 3.1 | 3.0 | 3.0 |
| 22 | 3.3 | 2.2 | 2.8 | 2.5 |
| 23 | 2.4 | 1.3 | 2.0 | 1.8 |

**M6 — Bike type and station coverage**
| Rider type | Bike type | Trips | % of rider type | % with start station | % with end station | % with both |
|---|---|---:|---:|---:|---:|---:|
| Casual | Classic | 667,976 | 34.9 | 100.0 | 100.0 | 100.0 |
| Casual | Electric | 1,247,780 | 65.1 | 69.6 | 66.6 | 51.5 |
| Member | Classic | 1,274,447 | 36.6 | 100.0 | 100.0 | 100.0 |
| Member | Electric | 2,209,620 | 63.4 | 67.6 | 67.9 | 48.7 |

### 1.3 What it means [A]
1. **Casuals lean to weekends — but most casual trips are on weekdays.** Weekend share is 37.2% vs 23.4% for members, so 62.8% of casual trips are Monday–Friday (M3). "Casuals are weekend riders" would point the campaign at the wrong trips; the weekday casual trips are the pool Level 2 segments.
2. **Casual riding is strongly seasonal.** Jun–Aug holds 47.5% of casual trips; Dec–Feb about 4% (M4). Relevant to campaign timing (Level 3).
3. **Ride length is a weak separator.** The median gap is 3.15 min (H3 threshold: 5). The difference sits in the longest rides (casual p75 21.68 vs member 14.67 min) and almost disappears in winter (7.40 vs 7.11). M2 does not separate bike types, and 65% of casual trips are e-bikes (M6) — read with care.
4. **Weekday evenings already look member-like.** From 16:00 to 18:59 the casual weekday hour shares are close to members' (9.1/11.0/9.4 vs 9.9/11.9/8.8); the morning peak is about half of members' (M5). First lead for Level 2.
5. **Station analysis will not cover every trip.** About a third of e-bike trips lack a station at one end (M6). Level 2 states the exact coverage of H2 from its own query.

### 1.4 Limits of these numbers
- Trip shares, not people: a few frequent casual riders can make up many trips (no rider IDs).
- Behaviour is not intent: a trip that looks like a member trip does not show the rider would buy a membership (charter §9).
- Weekdays include US public holidays (`docs/data_notes.md` §10).

### 1.5 Open before Level 2
- **H1 hour window** ("07:00–09:00 / 16:00–18:00" → start hours 7–8 and 16–17, or 7–9 and 16–18?) — decision pending. M5 had been seen before this decision; the Decision Log entry must say so.

---

## 2. Level 2 — Member-like casual trip segments
_To come: H1 and H2 verdicts, segment sizes as share of casual trips._

## 3. Stability — 2024 beside 2025
_To come: H1–H3 metrics for 2024, each marked held / shifted (charter §5)._
