# Tableau Build Guide — Dashboard Page 1 (Level 1)

Status: **Page 1: sheets 1–3 checked, published, phone layout confirmed (2026-12-01) · Page 2: sheets 4–5 checked (2026-12-02); sheet 6 and layout to follow**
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
6. **Footnote:** Objects → drag **Text** to the **bottom edge** → type two lines (size 9):
   - *Each colour adds up to 100%: bars and lines show the share of the rider type's own trips.*
   - *Shares of valid 2025 bike trips (cleaned; e-scooters excluded). Trips, not riders. Times: Chicago local. Data: Divvy trip data, Lyft Bikes and Scooters, LLC (Divvy Data License Agreement). Method & SQL: github.com/Chhoulong-Banh/cyclistic-bike-share-analysis*
7. **Chart titles:** double-click each title → *Weekday trips by start hour* · *Trips by day of week* · *Trips by month*. (The left axis already says what the % is; the footnote says each colour adds up to 100%.)
8. **Legends:** keep **one** colour legend (v1 removed all of them — fixed in Part G, Tab: dashboard, step 4).
9. **Name:** double-click the dashboard tab → `Level 1 - Casual vs member`.
10. **Check on the dashboard:** hour 17 casual 11.0%, Saturday casual 20.6%, August casual 16.9%.
11. **Publish:** **File → Save to Tableau Public As…** → sign in → `Cyclistic - Level 1: How casual riders and members ride (2025)` → Save. Everything on Tableau Public is public (data included — aggregates only, allowed).

---

## Part G — Version 2 fixes (from the 2026-12-01 review)

**Fixes:** colour legend, plain-word titles, hour and month labels without empty space, month names instead of numbers, no repeated bar labels. Renaming a field in the Data pane changes it on every sheet that uses it.

**Tab: Weekday hours**
1. **Open the tab:** click **Weekday hours** at the bottom.
2. **Hours as categories:** on the **Columns** shelf, click **▼** on the hour pill → **Discrete** (pill turns blue; labels show 0–23).
3. **Keep lines — optional, only if the chart turned into bars:** Marks card dropdown → **Line**.
4. **Hide the hour label:** right-click the grey `start_hour` label under the numbers → **Hide Field Labels for Columns**.
5. **Rename share:** in the Data pane (left list), right-click `Share within day type` → **Rename** → `% of weekday trips` → **Enter**.

**Tab: Day of week**
1. **Open the tab:** click **Day of week** at the bottom.
2. **Remove repeated labels:** at the top of the chart, right-click the `member_casual` label → untick **Show Header**. The *casual / member* labels under the bars disappear.
3. **Remove field label:** right-click the remaining grey label at the top → **Hide Field Labels for Columns**.
4. **Rename share:** in the Data pane, right-click `Share of rider type` → **Rename** → `% of trips` → **Enter**. The left axis title changes here *and* on the Month tab.
5. **Rename rider type:** in the Data pane, right-click `member_casual` → **Rename** → `Rider type` → **Enter**. The legend title on the dashboard changes too; calculated fields update automatically.

**Tab: Month**
1. **Open the tab:** click **Month** at the bottom.
2. **Remove the number pill:** drag the `month` pill off the **Columns** shelf and drop it on the grey area outside the chart. It disappears.
3. **Add the date:** drag `month_start` from the Data pane to **Columns**. The pill shows `YEAR(month_start)`.
4. **Show month names:** click **▼** on that pill → in the **upper** list of date options, choose **Month** (example *May*). Labels read *January … December*, in calendar order.
5. **Keep lines — optional, only if the chart turned into bars:** Marks card dropdown → **Line**.
6. **Hide the field label:** right-click the grey `Month of month_start` label → **Hide Field Labels for Columns**.
7. **Short names — optional:** right-click any month name → **Format…** → under **Dates** choose **Abbreviation** (*Jan, Feb …*).

**Tab: dashboard (Level 1 - Casual vs member)**
1. **Open the tab:** click the dashboard tab at the bottom.
2. **Short chart titles:** double-click each title → **Ctrl+A** → type the new title → **OK**:
   - *Weekday trips by start hour*
   - *Trips by day of week*
   - *Trips by month*
3. **Footnote first line:** double-click the footnote → click at the very start → type *Each colour adds up to 100%: bars and lines show the share of the rider type's own trips.* → **Enter** (new line) → **OK**. The full final footnote is in Part F step 6.
4. **Colour legend:** click once on the **Weekday hours** chart (a grey border appears) → click **▼** on the border's top-right edge → **Legends → Color Legend (Rider type)** → drag the legend to the top right, next to the headline.
5. **Republish:** menu **File → Save to Tableau Public** (saves over v1, same name).
6. **Check:** short titles · hours 0–23 · month names Jan–Dec · legend titled **Rider type**: casual = blue, member = orange · footnote starts with *Each colour adds up to 100%* · hour 17 casual **11.0%** · Saturday casual **20.6%** · August casual **16.9%**. ✅ checked 2026-12-01 (v2).

**If something looks wrong**
| You see | Cause | Fix |
|---|---|---|
| Can't rename the hour label | Discrete pills have a field label, not an axis title | Hide it (Weekday hours step 4); the title says *by start hour* and the footnote says Chicago time |
| No **Rename** in the menu | Right-clicked a pill or the chart, not the Data pane | Right-click the field in the **Data pane** (left list) |
| A chart became bars after switching to Discrete or adding the date | Discrete fields default to bars | Weekday hours step 3 / Month step 5 |
| `month_start` has an **Abc** icon, not a calendar | Read as text | Data pane → right-click `month_start` → **Change Data Type → Date** |
| Only one point, labelled *2025* | Month step 4 not done (still YEAR) | Pill **▼ → Month** from the upper list |
| 24 months / two years | `trip_year` filter lost | Re-add `trip_year` filter = 2025 |
| No **Legends** option | Chart not selected | Dashboard step 4: click the chart first so its grey border shows |
| Legend still says `member_casual` | Rename not saved | Day of week step 5, press **Enter** |
| Title box shows `<Sheet Name>` | Default title text | **Ctrl+A** and type the full title over it |
| Check values changed | Renaming never changes values — a filter was lost | Re-check `trip_year` = 2025 (and `is_weekend` = false on Weekday hours) |

---

## Part H — Phone layout ✅ phone view confirmed on a real phone 2026-12-01

**Why:** v1 was unusable at phone width (375 px: charts collapse, titles overlap). A phone layout stacks the same charts vertically so the page scrolls.

**Tab: dashboard (Level 1 - Casual vs member)**
1. **Open the tab:** click the dashboard tab at the bottom.
2. **Device Preview:** in the left **Dashboard** pane, at the top, click **Device Preview**.
3. **Choose phone:** in the grey bar that appears above the dashboard, **Device type → Phone**.
4. **Add the layout:** click **Add Phone Layout** (top right of the left pane). A **Phone** entry appears in the left pane under *Default*.
5. **Take control of the layout:** with **Phone** selected, change **Layout** from *Automatic* to **Custom**. If you don't see this option, skip — your version is already custom.
6. **Stack in this order:** in the left pane, open the **Layout** tab → **Item hierarchy** → drag the items into this order, top to bottom: headline text → legend → Weekday hours → Day of week → Month → footnote text.
7. **Fit each chart:** click a chart → **Layout** tab → **Fit: Fit Width** → **Height: 350**. Do this for all 3 charts.
8. **Fit the text:** click the headline → **Fit Width**; same for the footnote and the legend.
9. **Preview:** scroll the phone preview top to bottom — every chart has its title, the lines/bars are visible, the legend sits above the first chart.
10. **Exit preview:** click **Device Preview** again. Your desktop layout is unchanged.
11. **Republish:** menu **File → Save to Tableau Public**.
12. **Check on a real phone:** open the dashboard link on your phone → scroll → hover is a tap: tap hour 17 on the casual line → **11.0%**.

**If something looks wrong**
| You see | Cause | Fix |
|---|---|---|
| No **Add Phone Layout** button | Device Preview not on, or Phone not chosen | Steps 2–3 |
| Desktop dashboard changed too | Edited while **Default** was selected | Select **Phone** in the left pane before steps 5–8 |
| A chart is missing on the phone | Item removed from the phone layout | Drag the sheet from the left pane into the phone canvas |
| Charts still squashed | Height too small | Step 7: raise Height to 400 |
| Phone link still shows the old view | Not republished, or browser cache | Step 11, then refresh on the phone |

---

# Dashboard page 2 (Level 2)
Data: `exports/l2_segment_sizes.csv`, `exports/l2_station_stats.csv`, `exports/l2_scorecard.csv`, made by `scripts/05_export_l2.py` (SETUP step 13). Check values come from [`analysis_results.md`](analysis_results.md) §2.

## Part I — Connect the page 2 data ✅ done 2026-12-02

**Tab: any worksheet**
1. **Open your workbook:** in Tableau Public desktop, menu **File → Open from Tableau Public…** → sign in → choose *Cyclistic - Level 1: How casual riders and members ride (2025)*. Skip if it's already open.
2. **Add the segment file:** menu **Data → New Data Source → Text file** → `exports\l2_segment_sizes.csv` → **Open**.
3. **Add the station file:** repeat step 2 with `exports\l2_station_stats.csv`.
4. **Add the scorecard file:** repeat step 2 with `exports\l2_scorecard.csv`.
5. **Check:** open any worksheet → the top of the **Data pane** lists your Level 1 file **and** the 3 new files. Clicking a name switches the fields shown below it.

## Part J — Sheet 4 "Segments" ✅ checked 2026-12-02

**Shows:** for each segment, % of casual trips vs % of member trips (2025), with both H1 windows.

**Tab: new worksheet**
1. **New sheet:** click the **New Worksheet** icon at the bottom.
2. **Pick the data:** at the top of the Data pane, click **l2_segment_sizes**.
3. **Create the share:** menu **Analysis → Create Calculated Field…** → name `% of rider type's trips` → formula
   `SUM([trips]) / SUM([rider_type_trips])` → **OK**.
4. **Format as %:** right-click `% of rider type's trips` in the Data pane → **Default Properties → Number Format… → Percentage → 1 decimal** → **OK**.
5. **Create the label:** **Analysis → Create Calculated Field…** → name `Segment label` → formula
   `[segment] + IF [h1_window] = "n/a" THEN "" ELSE " (" + [h1_window] + ")" END` → **OK**.
6. **Segments down the side:** drag `Segment label` to **Rows**.
7. **Casual and member side by side:** drag `member_casual` to **Rows** too, to the **right of** `Segment label`.
8. **Share across:** drag `% of rider type's trips` to **Columns**.
9. **Colour:** drag `member_casual` onto **Color** (Marks card).
10. **2025 only:** drag `trip_year` to **Filters** → *All values* → **Next** → min **2025**, max **2025** → **OK**.
11. **Segment order:** `Segment label` pill **▼ → Sort…** → Sort By **Field** → **Ascending** → Field Name **seg_order**, Aggregation **Minimum** → close.
12. **Hide repeated labels:** right-click any *casual* label next to the bars → untick **Show Header**.
13. **Legend title:** in the Data pane, right-click `member_casual` → **Rename** → `Rider type` → **Enter**. The legend now reads **Rider type**, like page 1 (this file has its own copy of the field).
14. **Check:** hover the bars → S1 *(decided 7-9 / 16-18)* casual **25.4%** · S1 *(literal 7-8 / 16-17)* casual **17.3%** · Unique total *(decided)* casual **33.5%** · Unique total *(literal)* casual **26.6%** · S4 *(decided)* member **9.9%**. ✅ matched 2026-12-02.
15. **Rename:** double-click the sheet tab → `Segments`.

**If something looks wrong**
| You see | Cause | Fix |
|---|---|---|
| Shares over 100% or about 2× too high | `trip_year` filter missing (both years added together) | Step 10 |
| One bar per segment with two colours stacked | `member_casual` not on Rows | Step 7 |
| Calculated field shows an error | Typo, or a field name differs | Copy the formula exactly; field names must match the Data pane |
| Segments in alphabetical order | Sort not set | Step 11 |
| Fields from the Level 1 file are listed | Wrong data source selected | Step 2 |

## Part K — Sheet 5 "Member-heavy stations" ✅ checked 2026-12-02

**Shows:** the 22 stations in the H2 set (busiest 50 with member share ≥ 70%), by casual trips, 2025.

**Tab: new worksheet**
1. **New sheet:** click the **New Worksheet** icon at the bottom.
2. **Pick the data:** at the top of the Data pane, click **l2_station_stats**. The field list below now shows `station`, `trips_casual`, `in_h2_set` and others.
3. **Member-heavy only:** drag `in_h2_set` to **Filters** → tick only **true** → **OK**. Nothing changes on the canvas yet — that's normal; filters only decide which rows will show.
4. **2025 only:** drag `trip_year` to **Filters** → *All values* → **Next** → min **2025**, max **2025** → **OK**. Still nothing on the canvas; two pills now sit in the Filters box.
5. **Stations down the side:** drag `station` from the Data pane onto the **Rows** shelf (the strip labelled *Rows* at the top).
   - Tableau may warn that `station` has **more than 1,000 members**. This is a speed warning, not an error: it counts every station name in the file before applying your filters. Click **Add all members** (or **OK**).
   - You should then see **22 station names** down the left, each followed by "Abc" (no numbers yet).
6. **Casual trips across:** drag `trips_casual` onto the **Columns** shelf. It shows as `SUM(trips_casual)` — correct here, one row per station. The "Abc" turns into **horizontal bars**, one per station.
7. **Biggest first:** `station` pill **▼ → Sort…** → Sort By **Field** → **Descending** → Field Name **trips_casual**, Aggregation **Sum** → close. The longest bar moves to the top.
8. **Numbers on the bars — optional:** drag `trips_casual` onto **Label** (Marks card).
9. **Check:** status bar at the bottom left says **22 marks** · top bar **Kingsbury St & Kinzie St 17,634** · second **Clark St & Elm St 16,653** · bottom **Franklin St & Monroe St 6,798**. ✅ matched 2026-12-02.
10. **Rename:** double-click the sheet tab → `Member-heavy stations`.

**If something looks wrong**
| You see | Cause | Fix |
|---|---|---|
| Warning: more than 1,000 members, when adding `station` | Tableau counts all names in the file first | Click **Add all members** — the filters still apply (step 5) |
| Hundreds of station names after the warning | A filter isn't working | Filters box: **▼ on `in_h2_set` → Edit Filter…** → only **true** ticked; **▼ on `trip_year` → Edit Filter…** → range 2025 to 2025 |
| Station names appear as colours, or in the Filters box | `station` dropped on the wrong shelf | Drag that pill off (drop it outside the shelves), then drop `station` on **Rows** |
| 40 marks, or values about double | Both years included | Step 4 |
| Bars in alphabetical order | Sort not set | Step 7 |
| No `in_h2_set` field | Wrong data source | Step 2 |

