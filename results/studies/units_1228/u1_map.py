"""U1 - THE MAP: every kind of unit play the board makes in every sport as the 12/28 code builds it, the size it
carries today, its record against the close (halves, seasons, placebo, a point worse) and at the early price."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ulib import *  # noqa
say = tee(__file__.replace(".py", ".out"))
ALL = {}
for lg in ("nhl", "nba", "ncaab", "nfl", "ncaaf"):
    R = rows(lg); ALL[lg] = R
    say(f"\n################ {lg}: {len(R)} sides, {min(r['date'] for r in R)} -> {max(r['date'] for r in R)}")
    cells = defaultdict(list)
    for r in R:
        u, lab = now_u(r)
        r["now_u"], r["lab"] = u, lab
        if u:
            cells[(lab, u)].append(r)
    dogs = [r for r in R if 100 <= r["odds"] <= 350]; favs = [r for r in R if -150 <= r["odds"] <= -101]
    for (lab, u), rs in sorted(cells.items(), key=lambda kv: (-kv[0][1], kv[0][0])):
        line(f"{u:g}u  {lab}", rs, say, pool=dogs if rs[0]["odds"] >= 100 else favs)
        e = [r for r in rs if r["early"]]
        if len(e) >= 15:
            a = st(e, key="early"); b_ = st(e)
            say(f"        early price n{a['n']} {a['roi']:+.1f}% (the same rows at the close {b_['roi']:+.1f}%)")
        s26 = [r for r in rs if r["sea"] == 2026]
        if s26:
            a = st(s26); say(f"        this season {a['w']}-{a['n'] - a['w']} {a['roi']:+.1f}%")
    say("  -- by size tier")
    for u in (0.5, 1.0, 2.0):
        T = [r for r in R if r["now_u"] == u]
        if T:
            line(f"tier {u:g}u", T, say)
    mline("THE BOARD TODAY", [r for r in R if r["now_u"]], lambda r: r["now_u"], say)
