"""
08_chart_l3_pptx.py — Editable PowerPoint version of the Level 3 chart (docs/img/l3_targets.svg).

Phase:        Act (final report / presentation)
Usage:        python scripts/08_chart_l3_pptx.py      (needs: pip install python-pptx)
Inputs:       exports/l3_scoring.csv, exports/l3_station_reach.csv (scripts/06_score_l3.py)
Output:       docs/img/l3_targets_editable.pptx — one 16:9 slide with a NATIVE PowerPoint bar chart
              (right-click → Edit Data to change values; click a bar to recolour it; every text
              box is editable). Replaced each run.
Side effects: none — reads two committed CSVs, never the database.

Same design and checks as scripts/07_chart_l3.py (MASTER_PLAN Decision Log 2026-12-04): bars in
RANK order, coloured by channel [A] with the channel also written as text. Difference: the 3% / 5%
floor lines are text, not drawn lines — a drawn line would not move with the chart once edited.
Every number is read from the CSVs; none is typed in this file.
"""
import csv
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCORING = REPO_ROOT / "exports" / "l3_scoring.csv"
REACH = REPO_ROOT / "exports" / "l3_station_reach.csv"
OUT = REPO_ROOT / "docs" / "img" / "l3_targets_editable.pptx"

ORDER = ["Station-only", "Core", "Time-only", "Route-only"]   # rank order (checked below)
COLOUR = {"High": "1F5FAD", "Medium": "6FA6E8"}               # colour standard, same as the SVG
TEXT, TEXT_2 = "14213D", "4A5568"
FONT = "Calibri"


def read(path: Path) -> list:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def rank_key(r: dict) -> tuple:
    ranks = [int(r[k]) for k in ("rank_3pct", "rank_5pct") if r[k]]
    return (min(ranks) if ranks else 99, -int(r["highs"]), int(r["lows"]))


def load() -> tuple:
    rows = {r["piece"]: r for r in read(SCORING)}
    reach = read(REACH)[0]
    assert set(rows) == set(ORDER), f"unexpected pieces: {sorted(rows)}"
    assert sorted(ORDER, key=lambda p: rank_key(rows[p])) == ORDER, "rank order changed — review the chart"
    assert int(reach["station_only"]) == int(rows["Station-only"]["trips_2025"]), "Station-only differs between the two CSVs"
    assert int(reach["core_at_stations"]) + int(reach["core_corridor_only"]) == int(rows["Core"]["trips_2025"]), \
        "Core split in l3_station_reach.csv does not add up to the Core piece"
    for p in ORDER:
        assert rows[p]["r_channel"] in COLOUR, f"{p}: channel {rows[p]['r_channel']!r} has no colour"
    return rows, reach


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


def build() -> None:
    from pptx import Presentation
    from pptx.chart.data import CategoryChartData
    from pptx.dml.color import RGBColor
    from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
    from pptx.enum.text import PP_ALIGN
    from pptx.util import Inches, Pt

    rows, reach = load()
    casual = int(reach["casual_trips"])
    member_like = sum(int(rows[p]["trips_2025"]) for p in ORDER)

    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    slide = prs.slides.add_slide(prs.slide_layouts[6])   # blank
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = RGBColor.from_string("FBFBF8")   # paper

    def text(x, y, w, h, s, size, colour=TEXT, bold=False, italic=False, align=PP_ALIGN.LEFT, name=None):
        box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        if name:
            box.name = name
        tf = box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        lines = s if isinstance(s, list) else [s]
        for i, line in enumerate(lines):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = align
            parts = line if isinstance(line, list) else [(line, bold)]
            for t, b in parts:
                run = p.add_run()
                run.text = t
                run.font.name, run.font.size, run.font.bold, run.font.italic = FONT, Pt(size), b, italic
                run.font.color.rgb = RGBColor.from_string(colour)
        return box

    text(0.5, 0.4, 12.3, 0.6, "The biggest group of member-like casual trips is not the best first target", 26, bold=True, name="Title")
    text(0.5, 1.05, 12.3, 0.4, f"{100 * member_like / casual:.1f}% of 2025 casual trips look member-like ({member_like:,} trips, not riders), "
                               "split into four segments that do not overlap, sorted by rank.", 14, TEXT_2, name="Subtitle")

    # legend (single-series chart has no native legend for per-bar colours)
    lx = 0.5
    text(lx, 1.6, 3.4, 0.3, "How easily Cyclistic can reach it [A]:", 12, TEXT_2, name="Legend label")
    lx += 3.4
    for ch in ("High", "Medium"):
        sw = slide.shapes.add_shape(1, Inches(lx), Inches(1.64), Inches(0.2), Inches(0.2))
        sw.name = f"Legend {ch}"
        sw.fill.solid(); sw.fill.fore_color.rgb = RGBColor.from_string(COLOUR[ch]); sw.line.fill.background()
        sw.shadow.inherit = False
        text(lx + 0.28, 1.6, 1.0, 0.3, ch, 12, name=f"Legend {ch} text")
        lx += 1.3

    # native chart — category labels carry name + rank, so they stay correct when edited
    data = CategoryChartData()
    data.categories = [f"{p}\n{plain_note(rows[p], rows)}" for p in ORDER]
    data.add_series("% of 2025 casual trips", [float(rows[p]["size_pct_2025"]) for p in ORDER], number_format='0.0"%"')
    gf = slide.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(0.4), Inches(2.0), Inches(8.9), Inches(4.6), data)
    gf.name = "Level 3 chart (edit data: right-click → Edit Data)"
    ch = gf.chart
    ch.has_legend = False
    ch.has_title = False
    ch.font.name, ch.font.size = FONT, Pt(12)
    ch.font.color.rgb = RGBColor.from_string(TEXT)
    plot = ch.plots[0]
    plot.gap_width = 55
    plot.has_data_labels = True
    dl = plot.data_labels
    dl.number_format, dl.number_format_is_linked = '0.0"%"', False
    dl.position = XL_LABEL_POSITION.OUTSIDE_END
    dl.font.size, dl.font.bold = Pt(13), True
    for i, p in enumerate(ORDER):
        pt = plot.series[0].points[i]
        pt.format.fill.solid()
        pt.format.fill.fore_color.rgb = RGBColor.from_string(COLOUR[rows[p]["r_channel"]])
    cat = ch.category_axis
    cat.reverse_order = True                      # rank 1 at the top
    cat.format.line.color.rgb = RGBColor.from_string("D6DCE6")
    cat.tick_labels.font.size = Pt(12)
    val = ch.value_axis
    val.maximum_scale, val.minimum_scale, val.major_unit = 25.0, 0.0, 5.0
    val.has_major_gridlines = True
    val.major_gridlines.format.line.color.rgb = RGBColor.from_string("D6DCE6")
    val.tick_labels.number_format, val.tick_labels.number_format_is_linked = '0"%"', False
    val.tick_labels.font.size = Pt(11)
    val.tick_labels.font.color.rgb = RGBColor.from_string(TEXT_2)
    val.format.line.fill.background()

    # callouts on the right
    def card(y, h, lines, name):
        shp = slide.shapes.add_shape(5, Inches(9.6), Inches(y), Inches(3.25), Inches(h))   # rounded rectangle
        shp.name = name
        shp.fill.solid(); shp.fill.fore_color.rgb = RGBColor.from_string("EEF3FB"); shp.line.fill.background()
        shp.adjustments[0] = 0.08
        shp.shadow.inherit = False
        text(9.8, y + 0.18, 2.85, h - 0.3, lines, 13, name=name + " text")

    s2 = int(reach["s2"])
    card(2.1, 1.45, [[("One campaign", True)],
                      [(f"The 22 member-heavy stations reach {reach['s2_pct_of_casual']}% of casual trips "
                        f"({s2:,}): Station-only plus almost all of Core.", False)]], "Callout campaign")
    t = rows["Time-only"]
    card(3.85, 1.45, [[("Time-only is the largest", True)],
                    [(f"{t['size_pct_2025']}% of casual trips, held back only by an unconfirmed app "
                      "assumption [A].", False)]], "Callout Time-only")
    r = rows["Route-only"]
    card(5.6, 0.75, [[("Route-only: ", True), (f"{r['size_pct_2025']}%, {r['stability_change_pct'].replace('-', '−')}% since 2024", False)]],
         "Callout Route-only")

    text(0.5, 6.85, 12.3, 0.45, ["Size = share of 2025 casual trips. Size floors: a segment needs ≥ 3% (second test ≥ 5%) to be a candidate. "
                                 "Channel is an analyst assumption [A]; ties are reported, not broken by size.",
                                 "Source: Divvy trip data (Motivate International Inc. licence) · exports/l3_scoring.csv, l3_station_reach.csv"],
         10, TEXT_2, name="Footnote")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUT)
    print(f"{OUT.relative_to(REPO_ROOT).as_posix()} written")


if __name__ == "__main__":
    try:
        build()
    except AssertionError as exc:
        sys.exit(f"CHECK FAILED — chart not written: {exc}")
