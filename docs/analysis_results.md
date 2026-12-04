# Analysis Results — Cyclistic Case Study

Status: **Levels 1, 2 and 3 recorded, with the 2024 stability table** · Level 3 test proposal in §5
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
Dashboard: [Tableau Public — Cyclistic: Casual riders vs members](https://public.tableau.com/app/profile/chhoulong.banh/viz/CyclisticCasualridersvsmembers/1_Howtheyride), page 1 *1. How they ride* (v2 2026-12-01, text updated 2026-12-02; check values match §1.2).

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

## 2. Level 2 — Which casual trips already look like member trips? (2025)

Source: [`sql/05_analyse_l2.sql`](../sql/05_analyse_l2.sql) · run 2026-12-02 on Azure PostgreSQL 18.6 · built-in checks 4a–4g passed (all 10,983,564 clean trips covered).
Definitions: fixed in the MASTER_PLAN Decision Log on 2026-12-02, before the run — H1 window, corridor rule, segments S1–S4, H2 denominator.
Dashboard: same workbook, page 2 *2. When and where* (published 2026-12-02; check values match §2.1–§2.3 and §3). On the dashboard the decided window is called *wide* and the literal window *narrow*.

### 2.1 Verdicts [E]
| Hypothesis | Measure | Casual | Member | Rule (charter §6) | Result |
|---|---|---:|---:|---|---|
| **H1** — decided window (hours 7–9, 16–18) | Weekday trips starting in the window | 25.4% | 38.6% | casual ≥ 20% | **PASS** |
| H1 — literal window (hours 7–8, 16–17), sensitivity | same | 17.3% | 28.3% | casual ≥ 20% | FAIL |
| **H2** | Trips starting or ending at the 22 member-heavy stations among the 50 busiest | 11.8% | 19.7% | casual ≥ 15% of all casual trips | **FAIL** |

- H1 passes only under the window decided **after** the Level 1 hour profile was seen; under the literal window it fails. Both are reported together.
- H2 also fails among casual trips that have a station (13.1%; station coverage 90.1%), so the denominator choice did not decide the result.

### 2.2 Segments [E]
| Segment | Casual trips | % of casual trips | % of member trips |
|---|---:|---:|---:|
| S1 When: weekday 7–9 / 16–18 | 486,091 | 25.4 | 38.6 |
| S2 Where: H2 station set | 226,128 | 11.8 | 19.7 |
| S3 Route: member corridor | 28,651 | 1.5 | 3.5 |
| **S4 Where + when: S1 and (S2 or S3)** | **82,512** | **4.3** | **9.9** |
| **Unique total: S1 or S2 or S3** | **641,409** | **33.5** | **49.8** |
| Overlap S1 and S2 | 78,598 | 4.1 | 9.4 |
| Overlap S1 and S3 | 9,715 | 0.5 | 1.4 |
| Overlap S2 and S3 | 16,949 | 0.9 | 2.1 |

Coverage: 90.1% of casual trips have a station at one end or both; 62.8% can be judged on corridors (both stations, not a round trip).
**Literal-window sensitivity** (hours 7–8, 16–17; source [`exports/l2_segment_sizes.csv`](../exports/l2_segment_sizes.csv) via [`scripts/05_export_l2.py`](../scripts/05_export_l2.py), 2026-12-02):

| Segment | Casual trips | % of casual trips | % of member trips |
|---|---:|---:|---:|
| S1 When (literal) | 332,381 | 17.3 | 28.3 |
| S4 Where + when (literal) | 61,406 | 3.2 | 7.7 |
| Unique total (literal) | 508,805 | 26.6 | 41.7 |

The unique total is 26.6% with the literal window and 33.5% with the decided window, so any headline uses the range or states both.

### 2.3 Where — the H2 station set (2025) [E]
| Rank (of 50 busiest) | Station | Trips (all) | Casual trips | Member share |
|---:|---|---:|---:|---:|
| 1 | Kingsbury St & Kinzie St | 79,491 | 17,634 | 77.8% |
| 6 | Clinton St & Washington Blvd | 60,561 | 10,654 | 82.4% |
| 7 | Clark St & Elm St | 57,992 | 16,653 | 71.3% |
| 8 | Canal St & Madison St | 57,725 | 14,034 | 75.7% |
| 9 | Clinton St & Madison St | 57,288 | 13,098 | 77.1% |
| 13 | Wells St & Elm St | 52,058 | 15,188 | 70.8% |
| 15 | State St & Chicago Ave | 51,317 | 13,379 | 73.9% |
| 16 | Wells St & Huron St | 48,406 | 14,117 | 70.8% |
| 18 | Clinton St & Jackson Blvd | 46,616 | 10,751 | 76.9% |
| 22 | Canal St & Adams St | 42,723 | 9,246 | 78.4% |
| 26 | Daley Center Plaza | 42,422 | 10,453 | 75.4% |
| 29 | University Ave & 57th St | 41,189 | 9,320 | 77.4% |
| 31 | Desplaines St & Kinzie St | 40,489 | 11,044 | 72.7% |
| 32 | Orleans St & Merchandise Mart Plaza | 39,795 | 10,647 | 73.2% |
| 37 | Kingsbury St & Erie St | 38,558 | 8,661 | 77.5% |
| 41 | Larrabee St & Kingsbury St | 36,951 | 7,772 | 79.0% |
| 43 | Broadway & Waveland Ave | 36,344 | 10,042 | 72.4% |
| 44 | Clark St & Lake St | 36,296 | 10,509 | 71.0% |
| 45 | Clinton St & Lake St | 36,010 | 8,107 | 77.5% |
| 47 | Franklin St & Monroe St | 35,565 | 6,798 | 80.9% |
| 49 | Green St & Madison St | 35,276 | 10,008 | 71.6% |
| 50 | Ellis Ave & 60th St | 34,792 | 7,632 | 78.1% |

### 2.4 Route — member corridors (2025) [E]
90 corridors meet the rule (≥ 1,000 trips, member share ≥ 70%). The 20 with most casual trips:

| Station A | Station B | Trips (all) | Casual trips | Member share |
|---|---|---:|---:|---:|
| Ellis Ave & 55th St | Ellis Ave & 60th St | 8,673 | 1,974 | 77.2% |
| Ellis Ave & 60th St | University Ave & 57th St | 7,546 | 1,421 | 81.2% |
| Kimbark Ave & 53rd St | University Ave & 57th St | 3,983 | 1,103 | 72.3% |
| Ellis Ave & 55th St | Kimbark Ave & 53rd St | 3,286 | 740 | 77.5% |
| Lake Park Ave & 56th St | University Ave & 57th St | 3,104 | 719 | 76.8% |
| Loomis St & Lexington St | Morgan St & Polk St | 3,155 | 640 | 79.7% |
| Kimbark Ave & 53rd St | Woodlawn Ave & 58th St | 1,860 | 535 | 71.2% |
| Blackstone Ave & 59th St | University Ave & 57th St | 3,610 | 530 | 85.3% |
| Calumet Ave & 33rd St | State St & 33rd St | 3,022 | 521 | 82.8% |
| Greenview Ave & Fullerton Ave | Sheffield Ave & Fullerton Ave | 1,922 | 501 | 73.9% |
| Shore Dr & 55th St | University Ave & 57th St | 1,695 | 488 | 71.2% |
| Desplaines St & Kinzie St | Kingsbury St & Kinzie St | 2,136 | 447 | 79.1% |
| Wells St & Concord Ln | Wells St & Elm St | 1,989 | 444 | 77.7% |
| Sheffield Ave & Fullerton Ave | Southport Ave & Wrightwood Ave | 2,218 | 424 | 80.9% |
| Ellis Ave & 53rd St | University Ave & 57th St | 1,775 | 414 | 76.7% |
| Wabash Ave & 16th St | Wabash Ave & Roosevelt Rd | 1,448 | 390 | 73.1% |
| Ellis Ave & 55th St | Shore Dr & 55th St | 1,867 | 385 | 79.4% |
| Dearborn Pkwy & Delaware Pl | Kingsbury St & Kinzie St | 1,297 | 375 | 71.1% |
| Lake Park Ave & 53rd St | University Ave & 57th St | 1,247 | 368 | 70.5% |
| Broadway & Cornelia Ave | Wilton Ave & Belmont Ave | 1,589 | 348 | 78.1% |

### 2.5 What it means [A]
1. **Timing is the strong signal; place is weak.** About a quarter of casual trips fall in rush hours (wider window), but only about 1 in 8 touch the member-heavy busy stations, against 1 in 5 for members.
2. **The member-heavy stations form two clusters:** West Loop / River North (Clinton and Canal Streets, the commuter-rail area) and Hyde Park (around University Ave & 57th St). The top corridors are almost all in Hyde Park. Who rides them (for example students or staff) cannot be shown from trip data.
3. **S4 is the actionable segment:** 4.3% of casual trips (82,512) combine a place and a time — rush hours at those stations or on those corridors. Small, but it is the only segment that tells marketing where *and* when. *Level 3 refined this: ranked as non-overlapping pieces, Station-only comes first and S4 (= Core) ties with it at the 3% floor (§4).*
4. **The segments pick out member-like riding:** 33.5% of casual trips fall in at least one segment, against 49.8% of member trips. Most of the casual share comes from S1, the window-dependent part.

### 2.6 Limits of these numbers
- Station coverage 90.1%, corridor coverage 62.8% (e-bike trips often lack a station).
- The H1 window was decided after the hour profile was seen; the literal window is reported beside it.
- The 1,000-trip corridor floor and the 70% member share are judgement thresholds, fixed before the run.
- Trips, not riders; member-like behaviour does not show intent to buy a membership (charter §9).

## 3. Stability — 2024 beside 2025 [E]
Source: [`sql/05_analyse_l2.sql`](../sql/05_analyse_l2.sql) (L2-7, L2-8) · same rules applied to each year's own data (Decision Log 2026-12-02) · held = same verdict in both years.

| Measure | 2024 | Verdict | 2025 | Verdict | Status |
|---|---:|---|---:|---|---|
| H1 casual % in hours 7–9 / 16–18 (≥ 20) | 24.9 | PASS | 25.4 | PASS | held |
| H1 literal, hours 7–8 / 16–17 (≥ 20) | 17.0 | FAIL | 17.3 | FAIL | held |
| H2 casual % at H2 station set (≥ 15) | 10.5 | FAIL | 11.8 | FAIL | held |
| H3 weekend casual % (≥ 33, gap ≥ 10) | 38.1 | PASS | 37.2 | PASS | held |
| H3 Jun–Aug casual % (≥ 30, gap ≥ 10) | 45.4 | PASS | 47.5 | PASS | held |
| H3 median gap, minutes (≥ 5) | 3.75 | FAIL | 3.15 | FAIL | held |

H2 station set: 18 stations in 2024, 22 in 2025, 16 in both.
Member corridors: 154 in 2024, 90 in 2025 (from [`exports/l2_member_corridors.csv`](../exports/l2_member_corridors.csv), 2026-12-02). Not one of the H1–H3 measures; recorded as context. The drop may reflect changed routes or station renaming between years (raw check R9: station IDs re-coded in 2025).
**Interpretation [A]:** all six verdicts held, so these are lasting patterns rather than a one-year effect. The member-heavy station set shifted slightly, but most of it stayed the same.

---

## 4. Level 3 — Which segments are the strongest conversion targets? (2025)

Source: [`sql/06_analyse_l3.sql`](../sql/06_analyse_l3.sql) (checks 3a–3d passed: pieces match Level 2 exactly) and [`scripts/06_score_l3.py`](../scripts/06_score_l3.py) → [`exports/l3_scoring.csv`](../exports/l3_scoring.csv), [`exports/l3_station_reach.csv`](../exports/l3_station_reach.csv) · SQL run 2026-12-03, scoring re-run 2026-12-04 · criterion v2 and its amendments fixed in the MASTER_PLAN Decision Log on 2026-12-03, **before** the run.
Method: the four Level 2 segments overlap, so casual trips are split into **non-overlapping pieces** (each trip counted once; called *segments* in the final report and charts). Size and reachability are shown side by side and **never combined**. Reachability can't be observed in trip data, so it is scored from proxies, and the channel score is an assumption **[A]**.

### 4.1 Scoring [E] (channel [A])
| Piece | What it is | Trips | % of casual | Tourist share* | Stability 2024→25 | Channel [A] | Rank, 3% floor | Rank, 5% floor |
|---|---|---:|---:|---:|---|---|---|---|
| **Station-only** | At a member-heavy station, not rush hour | 147,530 | 7.7 | 6.2% | High (+10.6%) | High | **1 (tie)** | **1** |
| **Core** | Rush hour at a member-heavy station or corridor (= S4) | 82,512 | 4.3 | 3.0% | High (+9.9%) | High | **1 (tie)** | below floor |
| Time-only | Rush hour, no member station or corridor | 403,579 | 21.1 | 15.6% | High (+0.4%) | Medium | 3 | 2 |
| Route-only | Member corridor only | 7,788 | 0.4 | 3.6% | **Low (−49.2%)** | Medium | below floor | below floor |

\*Trips touching one of the year's 10 busiest casual stations (lakefront and tourist sites), among trips with a station. Average for all casual trips: **18.1%**. All four pieces pass the gate.

### 4.2 What it means [A]
1. **Station-only ranks first at both size floors**, so the floor choice doesn't change the leader. At the 3% floor, Core ties with it. The rule reports the tie instead of breaking it on size, so **Moreno decides**.
2. **In practice, the two leaders share one channel.** A campaign at the 22 member-heavy stations reaches **226,128 casual trips (11.8%)**: 147,530 Station-only trips plus 78,598 Core trips at those stations. Only 3,914 Core trips (0.2%) are on corridors away from those stations ([`l3_station_reach.csv`](../exports/l3_station_reach.csv)). *This is the analyst's recommendation, not the rule's output.*
3. **The biggest piece is held back by an assumption, not by the data.** Time-only is 21.1% of casual trips, nearly three times Station-only, and it passes every data test. It ranks lower only because reaching riders by time of day assumes **app data Cyclistic hasn't shown it has**. If it does, Time-only ties for first. That's the first question to put to Moreno.
4. **Route-only is quality without volume.** It's the second least touristy piece, but once overlaps are removed it's 0.4% of casual trips, and it halved in a year. Most member-corridor trips already start or end at member-heavy stations.

### 4.3 Limits of these numbers
- **Trips, not riders.** 11.8% of trips isn't 11.8% of casual riders, and member-like riding doesn't show an intention to buy a membership.
- **Channel scores are judgement [A]**, fixed before the run, with one line of reasoning each in `l3_scoring.csv`. "Employer offer" fits most of the 22 stations (West Loop / River North), but some are in Hyde Park (university) and Lakeview.
- The **size floors (3%, 5%) and stability bands are judgement thresholds**, fixed before the run. Both floors are reported.
- **Tourist list:** Navy Pier doesn't appear in 2024 data ([data_notes §11](data_notes.md)). This affects only the 2024 tourist shares, and the gate uses 2025.
- **No conversion data:** nothing here measures who actually signs up. That's what the test (§5) is for.

---

## 5. Level 3 — How Moreno could test it [A]

Everything in this section is a **proposal to Moreno**: design choices and assumptions, not results. She decides whether, when and how to run it. No new numbers: every figure is from §1–§4.

### 5.1 What the test must answer
*Does a conversion offer turn more casual riders into annual members than no offer?* §4 shows **where** member-like casual riding happens. It cannot show who would **buy** — that is why a test is needed.

### 5.2 Step 1 — one question before anything else
Ask the product team: **can the app message riders by time of day, and link trips to accounts (internally, anonymised)?** It costs one question, and the answer decides whether a later app test (§5.4) is possible at all. It does not delay Test 1.

### 5.3 Test 1 — stations first
**Why stations first:** Cyclistic controls its stations, so this test can start now without waiting on any other capability. [A] A physical presence where riders already ride may also build loyalty better than a digital message — a belief this test helps check, not a finding.

| Element | Proposal [A] | Why |
|---|---|---|
| **Unit** | Stations, not riders | Trip data has no rider IDs, so riders can't be randomised; stations can |
| **Where** | The 22 member-heavy stations — they reach 226,128 casual trips (11.8%; §4.2) | The top-ranked pieces (Station-only, Core) share this channel |
| **Groups** | Stations split into **matched pairs** (similar casual volume, same area); one of each pair chosen at random for the offer | Only 22 stations, so pairing reduces luck in the split; area matching keeps West Loop / River North and Hyde Park balanced (§2.5) |
| **Offer** | Signage + in-app message at treatment stations (channel [A], §4.1) | The channel the scoring assumed |
| **Timing** | Within **Jun–Aug** | 47.5% of casual trips happen then (§1) |
| **Periods** | A pre-period with no offer, then the offer period of the same length, compared as **difference-in-differences** | Removes seasonal trends that hit both groups |
| **Spillover** | Pairs far enough apart that riders are unlikely to pass both | A control station that sees the offer weakens the test |

### 5.4 Test 2 — app, later and only if Step 1 says yes
If the app can message by time of day and link trips to accounts, the **Time-only** piece (21.1%, the biggest; §4.2 point 3) becomes reachable, and riders can be randomised at account level — a stronger test than 22 stations. Run it in a **later period**, never at the same time as Test 1.
**Never run both at once on the same riders:** a rider who sees the sign *and* gets the app message can't be credited to either offer, and splitting 22 stations into four groups leaves too few to trust. The two tests answer different questions — *does place work?* and *does timing work?* — so run them one after the other.

### 5.5 Success metric — fixed before launch
- **Primary:** new annual memberships from casual riders whose recent trips started at treatment stations, compared with control stations. **This needs Cyclistic's account data (§5.6); the trip data can't measure it.**
- **Guardrail:** casual trips at treatment stations must not fall by more than an agreed amount relative to controls — pushing conversion could put off riders who don't want to commit.
- **Decision rule:** the minimum lift worth paying for, the guardrail limit, and the test length needed to detect them are **set by Moreno with finance before launch** — they depend on today's conversion rate and the value of a member, which this analysis doesn't have. They are not changed after results are seen (same rule as the hypotheses).

### 5.6 Data Cyclistic needs (this analysis doesn't have it)
| Data | Why it's needed | Unlocks |
|---|---|---|
| Casual-to-member conversion events, with date | No primary metric without it | Both tests |
| Link between trips and accounts (internal, anonymised) | Trips → riders: is 11.8% of trips many riders or a few frequent ones? | Size in riders, not trips |
| App messaging by time and place | Decides whether Time-only is reachable | Test 2; may change the ranking |
| Records of who saw the offer | Shows who was actually exposed | Cleaner effect estimate |
| Current conversion rate and member value (finance) | Sets the minimum lift and test length | §5.5 decision rule |

### 5.7 Limits
- Test 1 measures conversions **near** the offer, not caused by seeing it; without exposure records the effect will look smaller than it is.
- 22 stations make a small test. If pairs can't be matched well, the result may be inconclusive — report that rather than stretch it.
- Trips, not riders, until the account link exists.
