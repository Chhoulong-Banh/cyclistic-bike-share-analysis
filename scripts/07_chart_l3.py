"""
07_chart_l3.py — Draw the Level 3 chart for the final report (SVG, no extra packages).

Phase:        Act (final report)
Usage:        python scripts/07_chart_l3.py
Inputs:       exports/l3_scoring.csv, exports/l3_station_reach.csv (scripts/06_score_l3.py)
Output:       docs/img/l3_targets.svg — replaced each run
Side effects: none — reads two committed CSVs, never the database.

Design (MASTER_PLAN Decision Log 2026-12-04): bars sorted by RANK, not size; coloured by
channel [A] (High / Medium) with the channel also written as text (never colour alone);
callout cards for the 22-station campaign, Time-only and Route-only;
subtitle says the bars are member-like casual TRIPS, not riders. Layout and wording mirror the editable
PowerPoint version (scripts/08_chart_l3_pptx.py): floors written in the labels, not drawn as lines.
Every number on the chart is read from the CSVs — none is typed in this file.
"""
import csv
import sys
from html import escape
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCORING = REPO_ROOT / "exports" / "l3_scoring.csv"
REACH = REPO_ROOT / "exports" / "l3_station_reach.csv"
OUT = REPO_ROOT / "docs" / "img" / "l3_targets.svg"

# Colour standard (MASTER_PLAN Decision Log 2026-12-04), validated with the dataviz palette validator:
# High/Medium CVD ΔE 22.6; Medium is below 3:1 contrast → every bar carries a visible value label.
COLOUR = {"High": "#1F5FAD", "Medium": "#6FA6E8"}   # colour standard: channel High / Medium (Decision Log 2026-12-04)
TEXT, TEXT_2, GRID, SURFACE = "#14213D", "#4A5568", "#D6DCE6", "#FBFBF8"   # ink, soft text, rule, paper
ORDER = ["Station-only", "Core", "Time-only", "Route-only"]   # rank order (checked below)


def read(path: Path) -> list:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def rank_key(r: dict) -> tuple:
    """Best rank at either floor first; pieces below both floors last."""
    ranks = [int(r[k]) for k in ("rank_3pct", "rank_5pct") if r[k]]
    return (min(ranks) if ranks else 99, -int(r["highs"]), int(r["lows"]))


def plain_note(r, rows):
    """Plain-English verdict for executives, derived from the ranks (never typed per segment)."""
    r3, r5 = r["rank_3pct"], r["rank_5pct"]
    if r5 == "1":
        return "Ranked 1st"
    if r3 == "1":
        return "Joint 1st, but under 5% of trips"
    if r3 or r5:
        return "Ranked lower: reach is uncertain [A]"
    return "Too small to target (under 3%)"


def build() -> str:
    rows = {r["piece"]: r for r in read(SCORING)}
    reach = read(REACH)[0]
    casual = int(reach["casual_trips"])

    # ---- checks: nothing drawn unless the data agrees with the design ------------
    assert set(rows) == set(ORDER), f"unexpected pieces: {sorted(rows)}"
    assert sorted(ORDER, key=lambda p: rank_key(rows[p])) == ORDER, "rank order changed — review the chart"
    member_like = sum(int(rows[p]["trips_2025"]) for p in ORDER)
    assert int(reach["station_only"]) == int(rows["Station-only"]["trips_2025"]), "Station-only differs between the two CSVs"
    assert int(reach["core_at_stations"]) + int(reach["core_corridor_only"]) == int(rows["Core"]["trips_2025"]), \
        "Core split in l3_station_reach.csv does not add up to the Core piece"
    for p in ORDER:
        assert rows[p]["r_channel"] in COLOUR, f"{p}: channel {rows[p]['r_channel']!r} has no colour"
    member_like_pct = 100.0 * member_like / casual

    # ---- layout: mirrors docs/img/l3_targets_editable.pptx (scripts/08_chart_l3_pptx.py) ----
    W, H = 1100, 560
    left, right = 250, 690                  # plot x-range
    top, row_h, bar_h = 168, 78, 40
    xmax = 25.0
    x = lambda v: left + (right - left) * v / xmax
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
           f'font-family="Calibri, Segoe UI, Helvetica, Arial, sans-serif" role="img" '
           f'aria-label="Level 3 conversion targets: four non-overlapping segments of member-like casual trips, sorted by rank">',
           f'<rect width="{W}" height="{H}" fill="{SURFACE}"/>']
    t = lambda xx, yy, s, size=13, fill=TEXT, weight="normal", anchor="start": out.append(
        f'<text x="{xx}" y="{yy}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}">{escape(s)}</text>')

    t(40, 46, "The biggest group of member-like casual trips is not the best first target", 26, weight="700")
    t(40, 80, f"{member_like_pct:.1f}% of 2025 casual trips look member-like ({member_like:,} trips, not riders), "
              "split into four segments that do not overlap, sorted by rank.", 15, TEXT_2)
    t(40, 120, "How easily Cyclistic can reach it [A]:", 14, TEXT_2)
    lx = 300
    for name in ("High", "Medium"):
        out.append(f'<rect x="{lx}" y="106" width="16" height="16" fill="{COLOUR[name]}"/>')
        t(lx + 24, 120, name, 14)
        lx += 110

    # value axis: gridlines every 5%, labels on top (as in the PowerPoint chart)
    plot_bottom = top + row_h * len(ORDER) - 10
    for v in range(0, 30, 5):
        out.append(f'<line x1="{x(v):.1f}" y1="{top - 14}" x2="{x(v):.1f}" y2="{plot_bottom}" '
                   f'stroke="{GRID if v else "#bfbfbf"}" stroke-width="1"/>')
        t(x(v), top - 22, f"{v}%", 12, TEXT_2, anchor="middle")

    for i, p in enumerate(ORDER):
        r = rows[p]
        y = top + i * row_h
        v = float(r["size_pct_2025"])
        w = max(x(v) - left, 2)
        out.append(f'<rect x="{left}" y="{y}" width="{w:.1f}" height="{bar_h}" fill="{COLOUR[r["r_channel"]]}">'
                   f'<title>{escape(p)}: {v}% of casual trips ({int(r["trips_2025"]):,}); channel {r["r_channel"]} [A]</title></rect>')
        t(left - 10, y + 17, p, 14, anchor="end")
        t(left - 10, y + 35, plain_note(r, rows), 14, TEXT_2, anchor="end")
        t(x(v) + 6, y + 26, f"{v}%", 15, weight="700")

    # callout cards on the right — same text as the PowerPoint slide
    def card(y, h, title, body_lines):
        out.append(f'<rect x="790" y="{y}" width="280" height="{h}" rx="8" fill="#EEF3FB"/>')
        t(808, y + 28, title, 15, weight="700")
        for k, line in enumerate(body_lines):
            t(808, y + 50 + 21 * k, line, 15)

    tr = rows["Time-only"]; rr = rows["Route-only"]
    card(top - 22, 118, "One campaign", ["The 22 member-heavy stations reach",
         f'{reach["s2_pct_of_casual"]}% of casual trips ({int(reach["s2"]):,}):', "Station-only plus almost all of Core."])
    card(top + 110, 118, "Time-only is the largest", [f'{tr["size_pct_2025"]}% of casual trips, held back only',
         "by an unconfirmed app assumption", "[A]."])
    rc = rr["stability_change_pct"].replace("-", "−")
    out.append(f'<rect x="790" y="{top + 244}" width="280" height="56" rx="8" fill="#EEF3FB"/>')
    out.append(f'<text x="808" y="{top + 278}" font-size="15" fill="{TEXT}"><tspan font-weight="700">Route-only:</tspan> '
               f'{rr["size_pct_2025"]}%, {rc}% since 2024</text>')

    t(40, H - 40, "Size = share of 2025 casual trips. Size floors: a segment needs ≥ 3% (second test ≥ 5%) to be a candidate. "
                  "Channel is an analyst assumption [A]; ties are reported, not broken by size.", 12, TEXT_2)
    t(40, H - 20, "Source: Divvy trip data (Motivate International Inc. licence) · exports/l3_scoring.csv, l3_station_reach.csv", 12, TEXT_2)
    out.append("</svg>")
    return "\n".join(out)


def main() -> None:
    try:
        svg = build()
    except AssertionError as exc:
        sys.exit(f"CHECK FAILED — chart not written: {exc}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    tmp = OUT.with_suffix(".svg.tmp")
    tmp.write_text(svg, encoding="utf-8")
    tmp.replace(OUT)
    print(f"{OUT.relative_to(REPO_ROOT).as_posix()} written")


if __name__ == "__main__":
    main()
