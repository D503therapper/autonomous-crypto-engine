"""12/22 daily studies - S2: THE HOT-ATS WEIGHT BY HOW THE GAP WAS MADE (today's Northeastern +16.5).
The stack's biggest weight (+0.03) is "the side across has beaten its spreads by 3+ MORE a game this season" - an
AVERAGE margin against the number. California got there on 7 covers in 12 (58%) - three of them by 17, 18 and 23 -
so the card's count line ("beat the spread in 8 of 11 ... nobody keeps that up") could not be said. THE QUESTION,
never asked: does the fade hold when the hot side's average is a FEW BLOWOUT COVERS (it covered under 60% of its
games) as it does when the average is A RUN OF COVERS (60%+)? If the first kind is a coin the weight should read the
count, not the average.

The rig: the 12/17 rows (daily_1217/funnel7.py - every college hoops spread side today's code would have seen,
2021-22 -> 12/16/2026, the closing number at its own juice; ~/.cache/d503_daily1217/rows). The hot side's covers are
counted off the game files before the tip (regular-season games with a closing spread, pushes out). Cells fixed
before the run: the side ACROSS a hot-ATS team (ats_gap -3 or less) by the hot team's cover share - under 50%,
50-59%, 60-69%, 70%+ - (a) every such spread side, (b) the stack play pool (+0.05 or more). A = 2021-22 .. 2024-25,
B = 2025-26 + this season. The control is the whole set the cell is cut from (a random same-size draw, 2,000).
python results/studies/daily_1222/s2_ats_how.py"""
import glob
import json
import math
import os
import random
import sys
from collections import defaultdict

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402

ROWS = os.path.expanduser("~/.cache/d503_daily1217/rows")


def season(d):
    return int(d[:4]) + (1 if d[5:7] >= "07" else 0)


def load():
    rows, seen = [], set()
    for f in sorted(glob.glob(ROWS + "/s?.jsonl")):
        for ln in open(f):
            if not ln.strip():
                continue
            r = json.loads(ln)
            k = (r["gid"], r["side"])
            if k in seen or r.get("result") not in ("won", "lost") or r.get("line") is None:
                continue
            seen.add(k)
            r["won"] = r["result"] == "won"
            r["pf"] = (r["dec"] - 1) if r["won"] else -1.0
            r["s"] = season(r["date"])
            r["h"] = "A" if r["s"] <= 2025 else "B"
            r["x"] = r.get("x") or {}
            rows.append(r)
    return rows


def cover_table():
    """{(season, team id): [(start, covered?)]} - regular-season finals with a closing spread, pushes out."""
    by = defaultdict(list)
    for g in sd.load_games().values():
        if g["league"] != "ncaab" or g["status"] != "final" or str(g.get("stype") or "2") != "2" or g["start"] < "2021-08-01":
            continue
        try:
            sp = float(g["spread_home"])
            m = int(g["home_score"]) - int(g["away_score"])
        except (KeyError, TypeError, ValueError):
            continue
        if m + sp == 0:
            continue
        s = season(g["start"])
        by[(s, str(g["home"]))].append((g["start"], m + sp > 0))
        by[(s, str(g["away"]))].append((g["start"], m + sp < 0))
    for v in by.values():
        v.sort()
    return by


def st(rs):
    n = len(rs)
    if not n:
        return "    -"
    w = sum(r["won"] for r in rs)
    roi = sum(r["pf"] for r in rs) / n
    return f"{w:5d}-{n - w:<5d} {100.0 * w / n:5.1f}%  ROI {roi * 100:+6.1f}%"


def placebo(cell, pool, n=2000):
    if not cell or len(pool) <= len(cell):
        return "-"
    d = sum(r["won"] for r in cell) / len(cell)
    rnd = random.Random(1222)
    return sum(1 for _ in range(n) if sum(r["won"] for r in rnd.sample(pool, len(cell))) / len(cell) >= d)


def table(name, rs):
    print(f"== {name}: {st(rs)}")
    cuts = (("hot side covered under 50%", lambda q: q < 0.5), ("50-59%", lambda q: 0.5 <= q < 0.6),
            ("60-69%", lambda q: 0.6 <= q < 0.7), ("70%+", lambda q: q >= 0.7),
            ("UNDER 60% (a few big covers)", lambda q: q < 0.6), ("60%+ (a run of covers)", lambda q: q >= 0.6))
    for nm, ok in cuts:
        c = [r for r in rs if ok(r["q"])]
        up = defaultdict(float)
        for r in c:
            up[r["s"]] += r["pf"]
        print(f"   {nm:30s} {st(c)} | A {st([r for r in c if r['h'] == 'A'])} | B {st([r for r in c if r['h'] == 'B'])} | "
              f"seasons up {sum(1 for v in up.values() if v > 0)}/{len(up)} | a random draw as good {placebo(c, rs)} of 2,000")


def main():
    rows = load()
    cov = cover_table()
    games = sd.load_games()
    hot = []
    for r in rows:
        gap = r["x"].get("ats_gap")
        if gap is None or gap > -3:
            continue
        g = games.get(r["gid"])
        if not g:
            continue
        oid = str(g["away"] if r["side"] == "home" else g["home"])
        pre = [c for s, c in cov.get((season(g["start"]), oid), []) if s < g["start"]]
        if len(pre) < 5:
            continue
        r["q"] = sum(pre) / len(pre)
        r["k"], r["n"] = sum(pre), len(pre)
        hot.append(r)
    print(f"rows {len(rows)} | sides across a hot-ATS team (gap -3 or less, 5+ lined games): {len(hot)}")
    table("(a) every spread side across a hot-ATS team", hot)
    table("(b) the stack play pool (+0.05 or more) with the hot-ATS weight for it", [r for r in hot if (r.get("spread_stack") or 0) >= 0.05 - 1e-9])
    pair = [r for r in hot if (r.get("spread_stack") or 0) >= 0.05 - 1e-9 and (r.get("stack_n") or 0) == 2]
    table("(c) the pool on two weights only", pair)


if __name__ == "__main__":
    main()
