"""
06_score_l3.py — Export the Level 3 tables and score each piece with criterion v2.

Phase:        Analyse (Level 3) → Recommend
Usage:        python scripts/06_score_l3.py
Inputs:       clean.l3_piece_counts, clean.l3_tourist_stations (built by sql/06_analyse_l3.sql);
              private/.env
Outputs:      exports/l3_piece_counts.csv     — counts per year × rider × piece × flags (for checking)
              exports/l3_tourist_stations.csv — the top-10 list per year
              exports/l3_scoring.csv          — one row per 2025 casual piece: size, gate,
                                                stability, channel [A], candidate at 3% / 5%, rank
              — all replaced each run, only after every check passes
Side effects: none in the database — the session is READ ONLY.
Requires:     sql/06_analyse_l3.sql run

Criterion v2 — fixed in docs/MASTER_PLAN.md Decision Log on 2026-12-03, BEFORE this was run.
Size and reachability are written side by side and never multiplied or added together.
"""
import csv
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

REPO_ROOT = Path(__file__).resolve().parent.parent
EXPORT_DIR = REPO_ROOT / "exports"

# ---------------------------------------------------------------------------
# Criterion v2 constants — change ONLY through a Decision Log row
# ---------------------------------------------------------------------------
PIECES = ["Core", "Station-only", "Route-only", "Time-only"]   # 'None' is never a target
FLOORS_PCT = (3.0, 5.0)              # both reported; the result must say if the winner differs
STABILITY_HIGH_MIN = -10.0           # relative change 2024→2025 ≥ −10% → High
STABILITY_LOW_BELOW = -25.0          # relative change < −25% → Low; between → Medium
# R-channel [A]: analyst judgement, not data. One line of reason each, shown in the CSV.
CHANNEL = {
    "Core":         ("High",   "[A] Signage / in-app message at member-heavy stations and corridors during commute hours; Cyclistic owns both"),
    "Station-only": ("High",   "[A] Signage / in-app message at 22 member-heavy stations (office districts); employer offer; Cyclistic owns the stations"),
    "Route-only":   ("Medium", "[A] Mostly university corridors (UChicago, UIC): student plan needs a partnership Cyclistic does not have yet"),
    "Time-only":    ("Medium", "[A] No place to aim at; needs time-of-day in-app push, which assumes app data Cyclistic has not shown it has"),
}

PIECE_SQL = """
SELECT trip_year, member_casual, piece, touches_tourist::text AS touches_tourist,
       has_a_station::text AS has_a_station, trip_count
FROM clean.l3_piece_counts
ORDER BY trip_year, member_casual, piece, touches_tourist, has_a_station
"""
TOURIST_SQL = """
SELECT trip_year, casual_rank, station, trips_casual
FROM clean.l3_tourist_stations ORDER BY trip_year, casual_rank
"""


def pct(part: int, whole: int) -> float:
    """Percentage, unrounded (round only when writing — never compute from rounded values)."""
    return 100.0 * part / whole


def stability_level(change_pct: float) -> str:
    if change_pct >= STABILITY_HIGH_MIN:
        return "High"
    if change_pct < STABILITY_LOW_BELOW:
        return "Low"
    return "Medium"


def score(piece_rows: list) -> list:
    """Apply criterion v2 to the casual rows of l3_piece_counts. Returns one dict per piece.

    Raises AssertionError if any check fails (nothing is written then).
    """
    casual = [r for r in piece_rows if r["member_casual"] == "casual"]
    years = {"2024", "2025"}
    assert {r["trip_year"] for r in casual} == years, "both years must be present"

    def total(year, piece=None, tourist=None, station=None):
        return sum(int(r["trip_count"]) for r in casual
                   if r["trip_year"] == year
                   and (piece is None or r["piece"] == piece)
                   and (tourist is None or r["touches_tourist"] == tourist)
                   and (station is None or r["has_a_station"] == station))

    for y in years:
        assert total(y) > 0, f"no casual trips in {y}"
        for p in PIECES:   # non-vacuous: every piece must exist in both years
            assert total(y, p) > 0, f"{p} has no trips in {y}"
        # pieces + None = all casual trips (every trip in exactly one piece)
        assert sum(total(y, p) for p in PIECES + ["None"]) == total(y), f"pieces do not sum in {y}"

    # Gate reference: all casual trips, same per-trip measure, among trips with a station
    avg_tourist = pct(total("2025", tourist="true"), total("2025", station="true"))

    out = []
    for p in PIECES:
        size25, size24 = pct(total("2025", p), total("2025")), pct(total("2024", p), total("2024"))
        change = pct(size25 - size24, size24)
        tourist = pct(total("2025", p, tourist="true"), total("2025", p, station="true"))
        gate = tourist < avg_tourist
        stab = stability_level(change)
        chan, reason = CHANNEL[p]
        levels = [stab, chan]
        out.append({
            "piece": p,
            "trips_2025": total("2025", p),
            "size_pct_2025": round(size25, 1),
            "size_pct_2024": round(size24, 1),
            "stability_change_pct": round(change, 1),
            "r_stability": stab,
            "tourist_pct": round(tourist, 1),
            "tourist_avg_pct": round(avg_tourist, 1),
            "gate": "PASS" if gate else "FAIL",
            "r_channel": chan,
            "channel_reason": reason,
            "highs": levels.count("High"),
            "lows": levels.count("Low"),
            **{f"candidate_{int(f)}pct": "yes" if (size25 >= f and gate) else "no" for f in FLOORS_PCT},
        })

    # Rank among candidates: most Highs, then fewest Lows. Size is NOT a tie-breaker.
    for f in FLOORS_PCT:
        col = f"candidate_{int(f)}pct"
        cands = sorted((r for r in out if r[col] == "yes"), key=lambda r: (-r["highs"], r["lows"]))
        rank, prev = 0, None
        for i, r in enumerate(cands, 1):
            key = (r["highs"], r["lows"])
            rank = i if key != prev else rank
            prev = key
            r[f"rank_{int(f)}pct"] = rank
        for r in out:
            r.setdefault(f"rank_{int(f)}pct", "")

    # Sanity: shares of the four pieces + None add to 100 (unrounded)
    assert abs(sum(pct(total("2025", p), total("2025")) for p in PIECES + ["None"]) - 100) < 1e-9
    return out


def write_csv(rows: list, target: Path) -> None:
    tmp = target.with_suffix(".csv.tmp")
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def main() -> None:
    import db
    EXPORT_DIR.mkdir(exist_ok=True)
    pc_csv = EXPORT_DIR / "l3_piece_counts.csv"
    ts_csv = EXPORT_DIR / "l3_tourist_stations.csv"
    sc_csv = EXPORT_DIR / "l3_scoring.csv"
    targets = (pc_csv, ts_csv, sc_csv)
    raw_con = db.get_engine().raw_connection()
    try:
        raw_con.driver_connection.read_only = True
        with raw_con.cursor() as cur:
            for name in ("clean.l3_piece_counts", "clean.l3_tourist_stations"):
                cur.execute("SELECT to_regclass(%s)", (name,))
                if cur.fetchone()[0] is None:
                    sys.exit(f"Missing {name}. Run first: "
                             "python scripts/run_sql.py sql/06_analyse_l3.sql --allow-write")
            cur.execute(PIECE_SQL)
            cols = [d.name for d in cur.description]
            pieces = [dict(zip(cols, map(str, row))) for row in cur.fetchall()]
            cur.execute(TOURIST_SQL)
            cols_t = [d.name for d in cur.description]
            tourist = [dict(zip(cols_t, map(str, row))) for row in cur.fetchall()]
        raw_con.rollback()
    finally:
        raw_con.close()

    try:
        assert len(tourist) == 20, f"expected 10 tourist stations × 2 years, got {len(tourist)}"
        scoring = score(pieces)
        write_csv(pieces, pc_csv)
        write_csv(tourist, ts_csv)
        write_csv(scoring, sc_csv)
    except AssertionError as exc:
        for t in targets:
            t.with_suffix(".csv.tmp").unlink(missing_ok=True)
        sys.exit(f"CHECK FAILED — nothing written: {exc}")
    for t in targets:
        os.replace(t.with_suffix(".csv.tmp"), t)
    for r in scoring:
        print({k: r[k] for k in ("piece", "size_pct_2025", "gate", "r_stability", "r_channel",
                                 "candidate_3pct", "rank_3pct", "candidate_5pct", "rank_5pct")})


if __name__ == "__main__":
    main()
