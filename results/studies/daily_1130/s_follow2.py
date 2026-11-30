"""11/30 daily studies - S5's second check, on DISJOINT games, and its meeting with a built weight.
The cell: a college hoops dog +100..+350 facing a team off its season-low night (D1, inside 6 days).
  (a) the same idea on games the cell does not hold: the other team scored 12+ under its own season average in its
      last game, and it was NOT a season low;
  (b) the built weight it meets: sports.dog_spots gives a college dog +2 when "the favorite lost its last game" -
      that dog when the loss was / was not the favorite's season-low night;
  (c) the season's depth, cut finer (the cell's dose).
python results/studies/daily_1130/s_follow2.py"""
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib  # noqa: E402
import h  # noqa: E402
from core import LT, LH  # noqa: E402
import s_today as st  # noqa: E402
import s_follow as sf  # noqa: E402


def main():
    O = h.Out("f5b_ncaab_season_low_second_check", LT, LH)
    R = sf.Rows(O)
    d1set = st.d1()
    pts, last, info = defaultdict(list), {}, {}
    for g in st.full("ncaab"):
        ok = str(g["home"]) in d1set and str(g["away"]) in d1set
        for t, mine in ((g["home"], g["hs"]), (g["away"], g["as"])):
            k = (g["season"], t)
            p = last.get(k)
            if p and (st.ts(g["start"]) - st.ts(p["start"])) / 3600.0 <= 6 * 24 + 6:
                info[(g["id"], t)] = p
            if ok and g["stype"] == "2":
                prev = pts[k]
                won = (g["hs"] > g["as"]) == (t == g["home"])
                d = dict(start=g["start"], n=len(prev), won=won, low=len(prev) >= 5 and mine < min(prev),
                         under=(sum(prev) / len(prev) - mine) if prev else 0.0)
                last[k] = d
                prev.append(mine)
            elif g["stype"] == "2":
                last.pop(k, None)                     # a non-D1 game since: the D1 night is not "its last game"
    for g in st.priced("ncaab", d1set):
        for side, me_t, th_t in (("home", g["home"], g["away"]), ("away", g["away"], g["home"])):
            R.add("POOL every side", g, side)
            x = info.get((g["id"], th_t))
            if not x:
                continue
            if x["low"]:
                R.add("THE CELL (their last D1 game was their season low)", g, side)
                for lo, hi in ((5, 7), (8, 10), (11, 15), (16, 22), (23, 99)):
                    if lo <= x["n"] <= hi:
                        R.add(f"(c) the cell, their games before that night: {lo}-{hi}", g, side)
                if x["n"] >= 10:
                    R.add("(c) the cell, 10+ games before that night", g, side)
                    R.add("(c) the cell, 10+ games in, they LOST that night" if not x["won"] else "(c) the cell, 10+ games in, they WON that night", g, side)
            if not x["low"] and x["n"] >= 5 and x["under"] >= 12:
                R.add("(a) DISJOINT: they scored 12+ under their average last game, NOT a season low", g, side)
                if x["n"] >= 10:
                    R.add("(a) DISJOINT ... and 10+ games in", g, side)
            if not x["low"] and x["n"] >= 5 and 6 <= x["under"] < 12:
                R.add("(a) DISJOINT: they scored 6-12 under their average last game", g, side)
            if x["n"] >= 5 and x["under"] <= -12:
                R.add("(a) MIRROR: they scored 12+ OVER their average last game", g, side)
            if not x["won"]:
                R.add("(b) the built +2: the favorite lost its last game", g, side)
                R.add("(b) ... and that loss was its season low" if x["low"] else "(b) ... and that loss was NOT its season low", g, side)
                if x["n"] >= 10:
                    R.add("(b) ... 10+ games in, the loss was its season low" if x["low"] else "(b) ... 10+ games in, the loss was NOT its season low", g, side)
    O.p("== DOG +100..+350")
    for k in sorted(R.c):
        R.line(k, 100, 350, pool="POOL every side" if k.startswith(("(a) DISJOINT: they scored 12+", "(c) the cell, 10+", "(b) ... 10+ games in, the loss was its")) else None)
    O.p("== SMALL FAV -150..-101")
    for k in sorted(R.c):
        if k.startswith(("POOL", "THE CELL", "(a) DISJOINT: they scored 12+", "(c) the cell, 10+")):
            R.line(k, -150, -101)
    O.save()


if __name__ == "__main__":
    main()
