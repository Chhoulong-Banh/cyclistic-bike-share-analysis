# Tableau Build Guide — Dashboard Page 1 (Level 1)

Status: **Sheets 1–3 checked · dashboard v1 published (2026-12-01)** · v2 review fixes (Part G) to do
Tool: **Tableau Public desktop app** (Windows). The browser editor has fewer menus — differences noted where known.
Data: `exports/l1_trip_counts.csv` (+ `exports/l1_ride_length.csv` for medians), made by `scripts/04_export_l1.py` (SETUP step 11).

**Rules**
- Every share is **calculated in Tableau from `trip_count`** — never typed in.
- Each sheet has a **check value** from [`analysis_results.md`](analysis_results.md) §1. If the check fails, the chart is built wrong; stop and fix before moving on.
- All charts are **2025 only** (2024 is for the Level 2 stability table).

---

## Part A — The screen

| Area | Where | What it does |
|---|---|---|
| **Data pane** | Left column | Fields from the file. Icons: **Abc** = text, **#** = number, **=#** = calculated field |
| **Columns shelf** | Top strip "Columns" | Fields here go **across** (x-axis) |
| **Rows shelf** | Strip below "Rows" | Fields here go **up/down** (y-axis) |
| **Filters shelf** | Box on the left, above Marks | Keep only some values |
| **Marks card** | Below Filters (Color / Size / Label / Tooltip) | How marks look; a field on **Color** = one colour per value |
| **Canvas** | Middle | The chart |
| **Sheet tabs** | Bottom | Data Source, Sheet 1, … |

A field dropped on a shelf becomes a **pill**. **Green** = continuous (axis), **blue** = discrete (categories). Each pill has a **▼** arrow on its right end that opens its menu.

---

## Part B — Connect and create the calculated fields

**Connect:** Start page → **Connect → To a File → Text file** (not "Microsoft Excel") → `exports\l1_trip_counts.csv` → open the **Sheet 1** tab at the bottom.

**Calculated fields** — menu **Analysis → Create Calculated Field…**, type the name and formula, check that it says *"The calculation is valid"*, **OK**.

| Name | Formula | Used for |
|---|---|---|
| `Share within day type` | `SUM([trip_count]) / MIN({FIXED [trip_year], [member_casual], [is_weekend] : SUM([trip_count])})` | Hour chart (weekday only) |
| `Share of rider type` | `SUM([trip_count]) / MIN({FIXED [trip_year], [member_casual] : SUM([trip_count])})` | Day-of-week and month charts |

*Why FIXED:* the denominator is fixed per year × rider type (× weekday/weekend), so each share means "% of that group's trips" and does not change when the chart is filtered.

**Percentage format** (for each field): **right-click the field in the Data pane → Default Properties → Number Format… → Percentage → Decimal places 1 → OK.**
- If that menu is missing (e.g. browser editor): on the pill in Rows, **▼ → Format Number… → Percentage**, or **▼ → Format… → Pane tab → Numbers → Percentage**.

---

## Part C — Sheet 1 "Weekday hours" ✅ checked 2026-12-01

**Shows:** % of each rider type's **weekday** trips starting in each hour (2 lines: casual, member).

1. **Hours across:** drag `start_hour` to **Columns**. Pill shows `SUM(start_hour)` → **▼ → Dimension** (pill now reads `start_hour`).
2. **Share up:** drag `Share within day type` to **Rows**.
3. **Split by rider type:** drag `member_casual` onto **Color** (Marks card).
4. **2025 only:** drag `trip_year` to **Filters** → *All values* → **Next** → range min **2025**, max **2025** → **OK**.
5. **Weekdays only:** drag `is_weekend` to **Filters** → tick only **false** → **OK**.
6. **Line chart — optional, only if you don't already see 2 lines:** Marks card dropdown (*Automatic*) → **Line** (see Part E step 6 for details).
7. **Check:** hover hour **17** → casual **11.0%**, member **11.9%** (analysis_results §1.2, M5). ✅ matched 2026-12-01.
8. **Rename:** double-click the sheet tab → `Weekday hours`.

**If something looks wrong**
| You see | Cause | Fix |
|---|---|---|
| One dot / one bar | `start_hour` still SUM | Step 1: ▼ → Dimension |
| One line only | `member_casual` not on Color | Step 3 |
| Hour 17 shows 0.11 | Percentage format not set | Part B |
| Hour 17 ≈ 7% | Weekend filter missing or wrong field | Step 5; Rows must be *Share within day type* |
| Numbers far off | 2024 included | Step 4 |

---

## Part D — Sheet 2 "Day of week" ✅ checked 2026-12-01

**Shows:** % of each rider type's trips on each day of the week (grouped bars, all days).

1. **New sheet:** bottom bar → **New Worksheet** icon (sheet with +), or menu **Worksheet → New Worksheet**.
2. **Days across:** drag `day_name` to **Columns** (text → blue pill, no fix needed).
3. **Casual and member side by side:** drag `member_casual` to **Columns** too, to the **right of** `day_name`.
4. **Share up:** drag `Share of rider type` to **Rows** (not "within day type").
5. **Colour:** drag `member_casual` onto **Color** (Marks card).
6. **2025 only:** drag `trip_year` to **Filters** → *All values* → **Next** → min **2025**, max **2025** → **OK**. No `is_weekend` filter — this chart needs all 7 days.
7. **Calendar order:** `day_name` pill **▼ → Sort…** → Sort By **Field** → **Ascending** → Field Name **day_of_week**, Aggregation **Minimum** → close. Order becomes Sun … Sat.
8. **Bars — optional, only if you don't already see bars:** Marks card dropdown (*Automatic*) → **Bar**.
9. **Check:** casual **Sat 20.6%**, casual **Sun 16.5%**, member **Tue 15.9%** (analysis_results §1.2, M3). ✅ matched 2026-12-01. Casual Sat + Sun = 37.1% (≈ the 37.2% weekend share in §1.1; difference is rounding).
10. **Rename:** double-click the tab → `Day of week`.

| You see | Fix |
|---|---|
| Casual Saturday ≈ 7% | Wrong field on Rows — use *Share of rider type* |
| Days alphabetical | Step 7 |
| One bar per day | Step 3 — `member_casual` must also be on Columns |
| All one colour | Step 5 |

## Part E — Sheet 3 "Month" ✅ checked 2026-12-01

**Shows:** % of each rider type's trips in each month (2 lines, all days).

1. **New sheet:** **New Worksheet** icon at the bottom, or **Worksheet → New Worksheet**.
2. **Months across:** drag `month` to **Columns**. Pill shows `SUM(month)` → **▼ → Dimension**.
3. **Share up:** drag `Share of rider type` to **Rows** (same field as Sheet 2).
4. **Split by rider type:** drag `member_casual` onto **Color**.
5. **2025 only:** drag `trip_year` to **Filters** → *All values* → **Next** → min **2025**, max **2025** → **OK**. No weekend filter — all days.
6. **Line chart — optional, only if you don't already see 2 lines.**
   The chart type is set in the **Marks card** (box on the left, under Filters): the dropdown at its top shows **Automatic**. "Automatic" lets Tableau choose; with a green (continuous) `month` pill it usually draws lines by itself.
   - **Already 2 lines?** Skip this step.
   - **Bars or squares?** Click the **Automatic ▼** dropdown → pick **Line**.
   - **`month` pill is blue and no Line option?** On the `month` pill **▼ → Continuous** (turns green), then Line becomes available.
7. **Check:** casual **Aug 16.9%**, member **Aug 12.7%**, casual **Jan 1.2%** (analysis_results §1.2, M4). ✅ matched 2026-12-01.
8. **Rename:** double-click the tab → `Month`.

| You see | Fix |
|---|---|
| A single dot | Step 2 — `month` still SUM → ▼ → Dimension |
| August ≈ 8% | Wrong field — use *Share of rider type* |
| Values about half of expected | 2024 included — Step 5 |

## Part F — Dashboard layout and publishing ✅ published 2026-12-01 (v1)

**Live:** [Cyclistic-Level1Howcasualridersandmembersride2025/Level1-Casualvsmember](https://public.tableau.com/app/profile/chhoulong.banh/viz/Cyclistic-Level1Howcasualridersandmembersride2025/Level1-Casualvsmember)

1. **New dashboard:** bottom bar → **New Dashboard** icon (grid with +), or **Dashboard → New Dashboard**.
2. **Size:** left pane → **Size** → **Fixed size → Desktop Browser (1000 × 800)**.
3. **Main chart:** drag **Weekday hours** onto the canvas (fills the page).
4. **Two charts below:** drag **Day of week** until the grey shaded area covers the **bottom half** → drop; drag **Month** until the grey covers the **right half of that bottom area** → drop.
5. **Headline:** Objects → drag **Text** to the **top edge** → *Casual riders aren't just weekend riders: 62.8% of their 2025 trips were on weekdays, and their weekday evenings already look like members'.* (size 16, bold). 62.8% is copied from analysis_results §1.3.
6. **Footnote:** Objects → drag **Text** to the **bottom edge** → *Shares of valid 2025 bike trips (cleaned; e-scooters excluded). Trips, not riders. Times: Chicago local. Data: Divvy trip data, Lyft Bikes and Scooters, LLC (Divvy Data License Agreement). Method & SQL: github.com/Chhoulong-Banh/cyclistic-bike-share-analysis* (size 9).
7. **Chart titles:** double-click each title → *When weekday trips start (% of each rider type's weekday trips)* · *Trips by day of week (% of each rider type's trips)* · *Trips by month (% of each rider type's trips)*.
8. **Legends:** keep **one** colour legend (see Part G — v1 removed all of them).
9. **Name:** double-click the dashboard tab → `Level 1 - Casual vs member`.
10. **Check on the dashboard:** hour 17 casual 11.0%, Saturday casual 20.6%, August casual 16.9%.
11. **Publish:** **File → Save to Tableau Public As…** → sign in → `Cyclistic - Level 1: How casual riders and members ride (2025)` → Save. Everything on Tableau Public is public (data included — aggregates only, allowed).

---

## Part G — Fixes for version 2

**Why:** review of v1 on 2026-12-01 found 4 problems — no colour legend (readers can't tell casual from member), raw field names on the axes, odd axis ranges (hour −2), and repeated labels under the bars. Do the fixes **sheet by sheet**, in this order. Each takes 2–3 minutes.

### G1. Sheet "Weekday hours"

Open the **Weekday hours** tab at the bottom.

1. **Right-click** the numbers along the **bottom** of the chart (0, 2, 4 … 24) → **Edit Axis…**
2. A box opens. Find **Range** → choose **Fixed**.
3. Type **0** in *Fixed start* and **23** in *Fixed end*.
4. In the same box, find **Axis Titles → Title** → type `Start hour (Chicago time)`.
5. Close the box (**×** or **OK**).
6. **Right-click** the numbers on the **left side** (0.0%, 5.0%, 10.0%) → **Edit Axis…**
7. **Title** → type `% of weekday trips` → close.

✅ **Check:** the bottom axis now starts at 0 and ends at 23, and both axis titles are in plain words.

### G2. Sheet "Day of week"

Open the **Day of week** tab.

1. Below the bars you see the words *casual* and *member* repeated 14 times. **Right-click** any one of them → untick **Show Header**. They all disappear.
2. At the top of the chart there is a grey label `day_name / member_casual`. **Right-click** it → **Hide Field Labels for Columns**.
3. **Right-click** the numbers on the **left side** → **Edit Axis…** → **Title** → type `% of trips` → close.

✅ **Check:** only the day names (Sun … Sat) remain above the bars; the left axis says "% of trips".

### G3. Sheet "Month"

Open the **Month** tab.

1. **Right-click** the numbers along the **bottom** → **Edit Axis…**
2. **Range → Fixed** → start **1**, end **12**.
3. **Title** → type `Month (1 = January)` → close.
4. **Right-click** the numbers on the **left side** → **Edit Axis…** → **Title** → `% of trips` → close.

✅ **Check:** the bottom axis runs from 1 to 12.

### G4. Dashboard — add the colour legend (the most important fix)

Open the **Level 1 - Casual vs member** dashboard tab.

1. **Click once** on the big **Weekday hours** chart. A grey border appears around it, with small icons on its top-right edge.
2. Click the small **▼** icon (*More Options*) on that border.
3. Choose **Legends → Color Legend (member_casual)**.
4. A small legend box appears showing **casual** and **member** with their colours.
5. Drag it by its **top edge** to the top right of the dashboard, under the headline.

✅ **Check:** the legend shows **casual = blue** and **member = orange**, matching all three charts.

### G5. Republish and check

1. Menu **File → Save to Tableau Public**. It saves over v1 under the same name.
2. Open the link in your browser and hover the three check points: hour 17 casual **11.0%**, Saturday casual **20.6%**, August casual **16.9%**.

### G6. Phone layout — after G1–G5

v1 is unusable on a phone (checked at 375 px width: charts collapse, titles overlap). Steps will be added here once G1–G5 are done, because a phone layout copies the desktop dashboard.
