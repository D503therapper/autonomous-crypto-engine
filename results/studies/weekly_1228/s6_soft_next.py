"""12/28 - THE WEEKLY SIZING + EDGES REVIEW - S6: TWO BUILT NBA DOG WEIGHTS THE DAILIES QUEUED FOR MONDAY, on the live
tracker (data/sports lead rows, read only): the -2 on a dog whose FAVORITE's next game is soft (10/28 - a fade; no
stated judge; the 12/23 daily: "a fade that is not fading") and the +2 on a 12+ game slate (the 12/24 note: its home
half). Wins against the prices' break-even (the tracker keeps our price, not the no-vig close), by month.
Usage: python results/studies/weekly_1228/s6_soft_next.py > results/studies/weekly_1228/s6_soft_next.out"""
import math, os, sys
from collections import defaultdict
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, ROOT); os.chdir(ROOT)
import sports_data as sd  # noqa: E402
import sports_leads as sl  # noqa: E402


def dec(o):
    return 1 + (o / 100 if o > 0 else 100 / -o)


games = sd.load_games("nba")
by = defaultdict(list)
for r in sl.load():
    g = games.get(r["game_id"]) or {}
    if g.get("status") != "final" or r.get("market", "ml") != "ml":
        continue
    try:
        hs, as_ = float(g["home_score"]), float(g["away_score"])
    except (KeyError, TypeError, ValueError):
        continue
    won, o = (hs > as_) == (r["side"] == "home"), r.get("odds") or 100
    for t in r["tags"]:
        if t.startswith("NBA") and sl.counts(t, r.get("odds")):
            by[t].append((r["day"], won, o, r["side"]))


def show(nm, rs):
    if not rs:
        return
    n, w = len(rs), sum(x[1] for x in rs)
    q = [1 / dec(x[2]) for x in rs]
    fl = sum((dec(x[2]) - 1) if x[1] else -1 for x in rs) / n
    print(f"  {nm:62s} {w:3d}-{n - w:<3d} flat {100 * fl:+6.1f}% | break-even wins {sum(q):5.1f} (z {(w - sum(q)) / math.sqrt(sum(x * (1 - x) for x in q)):+.2f})")


for t in ("NBA dog, favorite's next game is soft (fade)", "NBA dog on a 12+ game slate", "NBA home dog on a 12+ game slate"):
    rs = by.get(t) or []
    print(f"== {t}")
    show("every graded row", rs)
    for m in sorted({x[0][:7] for x in rs}):
        show("   " + m, [x for x in rs if x[0][:7] == m])
    show("   home", [x for x in rs if x[3] == "home"]); show("   road", [x for x in rs if x[3] != "home"])
    show("   +100..+150", [x for x in rs if x[2] <= 150]); show("   +151..+350", [x for x in rs if x[2] > 150])
