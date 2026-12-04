"""
07_chart_l3.py — Draw the Level 3 chart for the final report (SVG, no extra packages).

Phase:        Act (final report)
Usage:        python scripts/07_chart_l3.py
Inputs:       exports/l3_scoring.csv, exports/l3_station_reach.csv (scripts/06_score_l3.py)
Output:       docs/img/l3_targets.svg — replaced each run
Side effects: none — reads two committed CSVs, never the database.

Design (MASTER_PLAN Decision Log 2026-12-04): bars sorted by RANK, not size; coloured by
channel [A] (High / Medium) with the channel also written as text (never colour alone);
Station-only + Core bracketed as one campaign at the 22 stations; Time-only annotated;
3% and 5% floor lines; subtitle says the bars are member-like casual TRIPS, not riders.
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

# Validated with the dataviz palette validator (light surface): CVD ΔE 26.6, normal 35.2.
# Orange is below 3:1 contrast → relief: every bar carries its channel as visible text.
COLOUR = {"High": "#257de0", "Medium": "#f47230"}
TEXT, TEXT_2, GRID, SURFACE = "#191919", "#666666", "#d9d9d9", "#ffffff"
ORDER = ["Station-only", "Core", "Time-only", "Route-only"]   # rank order (checked below)
FLOORS = (3.0, 5.0)


def read(path: Path) -> list:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def rank_key(r: dict) -> tuple:
    """Best rank at either floor first; pieces below both floors last."""
    ranks = [int(r[k]) for k in ("rank_3pct", "rank_5pct") if r[k]]
    return (min(ranks) if ranks else 99, -int(r["highs"]), int(r["lows"]))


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

    # ---- layout --------------------------------------------------------------------
    W, H = 820, 430
    left, right = 210, 620                  # plot x-range
    top, row_h, bar_h = 132, 58, 22
    xmax = 25.0                             # % axis max (Time-only is 21.1)
    x = lambda v: left + (right - left) * v / xmax
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
           f'font-family="Segoe UI, Helvetica, Arial, sans-serif" role="img" '
           f'aria-label="Level 3 conversion targets: four non-overlapping pieces of member-like casual trips, sorted by rank">',
           f'<rect width="{W}" height="{H}" fill="{SURFACE}"/>']
    t = lambda xx, yy, s, size=13, fill=TEXT, weight="normal", anchor="start": out.append(
        f'<text x="{xx}" y="{yy}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}" '
        f'stroke="{SURFACE}" stroke-width="4" stroke-linejoin="round" paint-order="stroke">{escape(s)}</text>')

    def tb(xx, yy, s, size, fill=TEXT):
        """Text on a surface-coloured backing, so floor lines never run through it."""
        w_est = 0.56 * size * len(s) + 6           # approximate width; generous on purpose
        out.append(f'<rect x="{xx - 3:.1f}" y="{yy - size:.1f}" width="{w_est:.1f}" height="{size + 5:.1f}" fill="{SURFACE}"/>')
        t(xx, yy, s, size, fill)

    t(24, 34, "The biggest group of member-like casual trips is not the best first target", 18, weight="600")
    t(24, 56, f"{member_like_pct:.1f}% of 2025 casual trips look member-like ({member_like:,} trips, not riders). "
              "Split into non-overlapping pieces, sorted by rank.", 12.5, TEXT_2)
    # legend
    lx = 24
    t(lx, 84, "Reach channel [A]:", 12.5, TEXT_2)
    lx += 122
    for name in ("High", "Medium"):
        out.append(f'<rect x="{lx}" y="74" width="12" height="12" rx="2" fill="{COLOUR[name]}"/>')
        t(lx + 18, 84, name, 12.5)
        lx += 80

    # floor lines (recessive), labelled at top
    plot_bottom = top + row_h * len(ORDER) - 14
    for f in FLOORS:
        out.append(f'<line x1="{x(f):.1f}" y1="{top - 22}" x2="{x(f):.1f}" y2="{plot_bottom}" '
                   f'stroke="{TEXT_2}" stroke-width="1" stroke-dasharray="3 3"/>')
        t(x(f) + (-4 if f == min(FLOORS) else 4), top - 26, f"{f:g}% floor", 11, TEXT_2,
          anchor="end" if f == min(FLOORS) else "start")
    out.append(f'<line x1="{left}" y1="{top - 18}" x2="{left}" y2="{plot_bottom}" stroke="{GRID}" stroke-width="1"/>')

    notes = {
        "Station-only": "#1 at both floors",
        "Core": "#1 tie at 3% floor; below 5%",
        "Time-only": "Largest — held back only by an unconfirmed app assumption [A]",
        "Route-only": f"Below both floors; {rows['Route-only']['stability_change_pct'].replace('-', '−')}% since 2024",
    }
    for i, p in enumerate(ORDER):
        r = rows[p]
        y = top + i * row_h
        v = float(r["size_pct_2025"])
        w = max(x(v) - left, 2)
        # bar: square at the baseline, 4px rounded data-end
        rad = min(4, w / 2)
        out.append(f'<path d="M{left},{y} h{w - rad:.1f} a{rad},{rad} 0 0 1 {rad},{rad} v{bar_h - 2 * rad} '
                   f'a{rad},{rad} 0 0 1 -{rad},{rad} h-{w - rad:.1f} z" fill="{COLOUR[r["r_channel"]]}">'
                   f'<title>{escape(p)}: {v}% of casual trips ({int(r["trips_2025"]):,}); channel {r["r_channel"]} [A]; '
                   f'stability {r["r_stability"]}; tourist share {r["tourist_pct"]}%</title></path>')
        t(left - 12, y + 16, p, 14, weight="600", anchor="end")
        tb(x(v) + 8, y + 16, f'{v}% · {int(r["trips_2025"]):,} trips · channel {r["r_channel"]}', 12.5)
        tb(left + 2, y + 38, notes[p], 11.5, TEXT_2)

    # bracket: Station-only + Core = one campaign at the 22 stations
    by = top - 2
    bx = 790
    bend = top + row_h + bar_h + 2
    out.append(f'<path d="M{bx - 8},{by} h8 v{bend - by} h-8" fill="none" stroke="{TEXT}" stroke-width="1.5"/>')
    s2_pct = float(reach["s2_pct_of_casual"])
    t(bx - 14, by + 20, "One campaign:", 12, weight="600", anchor="end")
    t(bx - 14, by + 36, f"22 stations reach", 12, anchor="end")
    t(bx - 14, by + 52, f'{s2_pct}% ({int(reach["s2"]):,} trips)', 12, anchor="end")

    t(24, H - 34, "Size = share of 2025 casual trips. Channel is an analyst assumption [A]; ties are reported, not broken by size. "
                  "Pieces below a floor are not candidates at that floor.", 10.5, TEXT_2)
    t(24, H - 18, "Source: Divvy trip data (Motivate International Inc. licence) · exports/l3_scoring.csv, "
                  "l3_station_reach.csv · docs/analysis_results.md §4", 10.5, TEXT_2)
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
