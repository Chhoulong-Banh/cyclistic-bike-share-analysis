# Cyclistic: Where casual riders already ride like members
*Final report · December 2026 · Prepared for Lily Moreno, Director of Marketing*

## The Answer
About **1 in 3 casual trips in 2025 (33.5%, 641,409 trips)** already look like member trips: weekday rush hours, or at the stations and on the routes where members dominate. The recommended first target is the **22 member-heavy stations**: one campaign there reaches **11.8% of casual trips** and covers almost all of the two highest-ranked segments. These patterns **held in 2024**, though the list of member-heavy stations shifted slightly. Proposed test: run the offer at half of those stations, compare new memberships with similar stations that get no offer, during June–August.

## 1. Question and approach
Cyclistic's finance team found annual members more profitable than casual riders, and the marketing goal is to convert casual riders into members. This analysis answers: **how do casual riders and members ride differently, and which differences point to the strongest conversion targets?**

It uses **10,983,564 Divvy bike trips** from 2024 and 2025, after cleaning; every one of the 11,413,562 original rows is accounted for, kept or removed with a counted reason. 2025 is the year tested; 2024 is used only to check whether the patterns repeat. Four rules shaped the work:
- **Trips, not riders.** The data has no rider IDs, so every share is a share of trips. 11.8% of trips is not 11.8% of riders.
- **Pass/fail rules set before looking at the data.** Three expectations (below) were each given a threshold in advance. One choice came later: the rush-hour window (trips starting 7–10 am or 4–7 pm) was set after seeing when trips happen, so the stricter original window (7–9 am or 4–6 pm) is always reported alongside it.
- **Assumptions are labelled [A]** — a judgement, not something the data shows.
- **Every number comes from saved code** that re-checks its own totals. AI helped draft and review the work; 14 of its errors were caught and corrected before they reached a finding.

The three expectations tested:

| | Expectation | Passes if |
|---|---|---|
| **H1 — When** | Casual trips concentrate in weekday rush hours | ≥ 20% of casual trips |
| **H2 — Where** | Casual trips start or end at member-heavy stations | ≥ 15% of casual trips |
| **H3 — Leisure pattern** | Casual trips lean to weekends, summer and longer rides | All three: weekends ≥ 33% and summer ≥ 30% (each ≥ 10 points above members); median ride ≥ 5 minutes longer |

A **member-heavy station** is one of the 50 busiest stations where at least 70% of trips are by members — 22 stations in 2025, mostly in the West Loop / River North commuter area, plus a cluster in Hyde Park (list in the appendix).

## 2. How casual riders and members differ
- **H3 was not confirmed:** 2 of its 3 parts passed.
- **Casual riders lean towards weekends, but most of their trips are on weekdays.** 37.2% of casual trips are at weekends (members: 23.4%), so **62.8% are Monday to Friday**. A "weekend riders" campaign would miss most of them.
- **Casual riding is strongly seasonal.** June to August holds **47.5%** of casual trips, against 36.0% for members.
- **Ride length barely separates them.** Casual median 11.89 minutes vs 8.74 for members, a gap of 3.15 minutes — below the 5-minute threshold, so this part of H3 failed.
- **Weekday evenings already look member-like.** Between 4 pm and 7 pm, the share of casual trips in each hour is close to members'.

## 3. Which casual trips look like member trips
Four groups of member-like trips were defined **before** the data was run: weekday rush-hour trips; trips at member-heavy stations; trips on member-heavy routes (a station pair with at least 1,000 trips a year, at least 70% by members); and rush-hour trips at those stations or routes.
- **Timing is the strong signal; place is weak.** **25.4%** of casual trips are weekday rush-hour trips (H1 passed; it fails under the stricter window, at 17.3%). Only **11.8%** touch a member-heavy station, against 19.7% for members (H2 failed: threshold 15%).
- **33.5%** of casual trips fall in at least one group (members: 49.8%).
- **All six results held in 2024**, so these are lasting patterns, not a one-year effect.
- Rush-hour trips at member-heavy places looked like the most actionable group. Ranking the groups without overlap (next section) refined this.

## 4. Which segments to target first
![Level 3 conversion targets](img/l3_targets.svg)

The groups overlap — one trip can be in several — so member-like casual trips were split into **four segments that do not overlap**, each trip counted once:

| Segment | What it is |
|---|---|
| **Station-only** | At a member-heavy station, outside rush hours |
| **Core** | Rush hours at a member-heavy station or route |
| **Time-only** | Rush hours, away from member-heavy stations and routes |
| **Route-only** | On a member-heavy route only |

Each segment is scored on **size** and on **reachability**, shown side by side and never combined. Reachability uses three tests: a **tourist check** (fewer trips at the 10 busiest lakefront and tourist stations than casual riders overall, 18.1%), **stability** (whether the segment held its size from 2024), and a **channel** Cyclistic could use to reach it [A]. A segment must also pass a **size floor** — at least 3% (and, as a second test, 5%) of casual trips — to be a candidate. All rules were fixed before scoring.
- **The biggest segment is not the best first target.** *Time-only* is **21.1%** of casual trips, but reaching riders by time of day assumes app data Cyclistic hasn't shown it has [A].
- ***Station-only* ranks first** (7.7%) at both size floors. *Core* (4.3%) ties with it at the 3% floor.
- **Both leaders share one channel.** A campaign at the 22 stations reaches **226,128 casual trips (11.8%)**.
- *Route-only* passes the tourist check but is **0.4%** of casual trips and **halved** since 2024 — quality without volume.

## 5. Recommendation
**Start with the 22 member-heavy stations.** Cyclistic controls them, so a test can start now and reach the two top-ranked segments at once. Before launch, ask the product team one question: **can the app message riders by time of day and link trips to accounts?** If yes, the largest segment (Time-only) becomes reachable for a second test. The tie between Station-only and Core is a decision for Marketing; it is not broken by size.

## 6. How to test it
- **Design:** pair the 22 stations by similar volume and area, and give the offer at one station of each pair, chosen at random, during **June–August**, when 47.5% of casual trips happen. Compare with the same weeks before the offer.
- **Primary measure:** new annual memberships from casual riders using offer stations vs the paired stations.
- **Safety check:** casual trips at offer stations must not fall by more than an agreed amount.
- **Decision rule:** Marketing and Finance set the smallest increase worth paying for, and the safety limit, **before launch**, and don't change them afterwards.
- **Never run the station and app offers at the same time on the same riders** — nobody could tell which one worked.

## 7. Data Cyclistic needs
1. Casual-to-member conversion events, with dates — without them there is no primary measure.
2. An internal, anonymised link between trips and accounts — turns trips into riders.
3. App messaging by time and place — decides whether Time-only is reachable.
4. Records of who saw the offer.
5. Current conversion rate and member value from Finance — sets the smallest increase worth paying for.

## 8. Limits and risks
- **Trips, not riders.** A few frequent riders could make up much of the 11.8%.
- **Reachability is an assumption [A]**, scored with simple tests fixed before the run.
- **Riding like a member is not wanting to become one.** The test measures that; this analysis cannot.
- **Risk to the business:** pushing conversion could put off casual riders who value not committing. The safety check exists to catch this.
- **22 stations make a small test.** If pairs can't be matched well, the result may be inconclusive, and it should be reported that way.

## 9. Reflection
I wrote my own guesses before seeing the data; **2 of 5 were right**. Before scoring the segments, I bet on member-heavy routes as the best target: they were among the least touristy, but **lost on size** (0.4%) — *check volume before quality.* On test design, my first instinct was to run both tests at once for accuracy; I learned that overlapping offers make it impossible to tell which one worked. AI drafted much of the code and text; I checked every result against saved queries, and **14 AI errors** were caught and logged.

---
## Appendix
**The 22 member-heavy stations (2025), busiest first:** Kingsbury St & Kinzie St · Clinton St & Washington Blvd · Clark St & Elm St · Canal St & Madison St · Clinton St & Madison St · Wells St & Elm St · State St & Chicago Ave · Wells St & Huron St · Clinton St & Jackson Blvd · Canal St & Adams St · Daley Center Plaza · University Ave & 57th St · Desplaines St & Kinzie St · Orleans St & Merchandise Mart Plaza · Kingsbury St & Erie St · Larrabee St & Kingsbury St · Broadway & Waveland Ave · Clark St & Lake St · Clinton St & Lake St · Franklin St & Monroe St · Green St & Madison St · Ellis Ave & 60th St.

**For reviewers — where each number comes from:** all results are in [`analysis_results.md`](analysis_results.md) (§1 Level 1, §2–§3 groups and 2024 check, §4 segments, §5 test), built by the SQL and Python files listed there; chart from [`exports/l3_scoring.csv`](../exports/l3_scoring.csv). Dashboard: [Tableau Public](https://public.tableau.com/app/profile/chhoulong.banh/viz/CyclisticCasualridersvsmembers/1_Howtheyride). Data: Divvy trip data, Motivate International Inc. licence.
