"""11/29 daily studies - the follow-up to S1-S4: with 24 dogs in the spot a flat ROI says little, so every side that
played 29-36 hours ago (a day game yesterday) is read at EVERY price: wins against what the no-vig close (and ESPN's
open) expected, by what the other side was doing.  python results/studies/daily_1129/s_follow.py [nhl nba]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib  # noqa: E402
from s_today import hours  # noqa: E402

out = []


def say(s=""):
    print(s)
    out.append(s)


def state(x):
    return "b2b (29h or less)" if x <= 29 else "a day game yesterday (29-36h)" if x < 36 else "rested (36h+)"


def run(lg):
    hrs, _ = hours(lg)
    cells = {}
    for g in lib.finals(lg):
        if g["stype"] != "2":
            continue
        a, b = hrs.get((g["id"], g["home"])), hrs.get((g["id"], g["away"]))
        if a is None or b is None:
            continue
        pc = lib.nv(g["mlh"], g["mla"])
        po = lib.nv(g["oh"], g["oa"]) if g["oh"] and g["oa"] else None
        for side, team, opp, o, won, is_home in lib.sides(g):
            me, th = (a, b) if is_home else (b, a)
            p = pc if is_home else 1 - pc
            q = None if po is None else (po if is_home else 1 - po)
            half = "2018-21" if g["season"] <= 2021 else "2022-26"
            for k in (f"{state(me)} vs {state(th)}", f"{state(me)} vs {state(th)} | {half}",
                      f"{state(me)} vs {state(th)} | {'home' if is_home else 'road'}"):
                c = cells.setdefault(k, dict(n=0, w=0, e=0.0, v=0.0, no=0, wo=0, eo=0.0, vo=0.0, pr=0.0, mv=0.0))
                c["n"] += 1
                c["w"] += won
                c["e"] += p
                c["v"] += p * (1 - p)
                c["pr"] += lib.profit(won, lib.dec(o))
                if q is not None:
                    c["no"] += 1
                    c["wo"] += won
                    c["eo"] += q
                    c["vo"] += q * (1 - q)
                    c["mv"] += (p - q) * 100
    say(f"== {lg}: every side at every price, wins against the no-vig close / ESPN's open")
    for k in sorted(cells):
        c = cells[k]
        if c["n"] < 8:
            continue
        z = (c["w"] - c["e"]) / math.sqrt(c["v"]) if c["v"] else 0
        zo = (c["wo"] - c["eo"]) / math.sqrt(c["vo"]) if c["vo"] else 0
        say(f"{k:76s} n {c['n']:5d} won {c['w']:5d} close expected {c['e']:7.1f} z {z:+5.2f} flat {c['pr']/c['n']*100:+6.1f}% | "
            f"open n {c['no']:5d} won {c['wo']:5d} expected {c['eo']:7.1f} z {zo:+5.2f} | close moved {c['mv']/c['no'] if c['no'] else 0:+.2f} to it")
    say()


for lg in (sys.argv[1:] or ["nhl", "nba"]):
    run(lg)
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "s_follow_out.txt"), "w").write("\n".join(out) + "\n")
