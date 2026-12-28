"""12/28 weekly - S9: this season's rows ON the rigs against each cell's own replay rate (the seasons before it): z
against the no-vig close, and z against the close + the cell's replay lift a play.
Usage: python results/studies/weekly_1228/s9_season.py > results/studies/weekly_1228/s9_season.out"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "units_1228"))
from ulib import *  # noqa
print("THIS SEASON'S ROWS ON THE RIGS against each cell's own replay rate (winners_1228 section 5's four cells + the sized kinds)")


def rd(nm, rs):
    old = [r for r in rs if r["sea"] < 2026]; new = [r for r in rs if r["sea"] == 2026]
    if not new or not old:
        print(f"  {nm:52s} -"); return
    a = st(old); b = st(new)
    lift = (a["w"] - a["e" if "e" in a else "exp"]) / a["n"]          # the replay's wins over the close, a play
    exp = sum(pm(r) for r in new); var = sum(pm(r) * (1 - pm(r)) for r in new)
    zr = (b["w"] - (exp + lift * b["n"])) / math.sqrt(var)
    print(f"  {nm:52s} before {a['w']}-{a['n'] - a['w']} {a['roi']:+.1f}% | this season {b['w']}-{b['n'] - b['w']} {b['roi']:+.1f}% | z against the close {b['z']:+.2f} | z against the replay's rate {zr:+.2f}")


N = rows("nba"); H = rows("nhl"); F = rows("nfl"); C = rows("ncaaf"); B = rows("ncaab")
for R in (N, H, F, C, B):
    for r in R:
        r["now_u"], r["lab"] = after_u(r)
rd("NBA Dog of the Day (gate 3)", [r for r in N if r.get("kind") == "dog"])
rd("NBA floor (under 3)", [r for r in N if r.get("kind") == "nbafloor"])
rd("NBA favorite play", [r for r in N if r.get("kind") == "nbafav"])
rd("NFL Dog (study 5+)", [r for r in F if r["lab"] == "nfl Dog (study 5+)"])
rd("NFL floor", [r for r in F if r["lab"] == "nfl floor"])
rd("NFL Lock", [r for r in F if r["lab"] == "nfl Lock"])
rd("college football Dog", [r for r in C if (r["lab"] or "").startswith("cfb Dog")])
rd("hockey Dog +100..+150 (2u)", [r for r in H if r["lab"] == "nhl Dog +100..+150" and r["now_u"] == 2])
rd("hockey runner-up +100..+150 (2u)", [r for r in H if r["lab"] == "nhl runner-up +100..+150" and r["now_u"] == 2])
rd("hockey favorite value play (1u)", [r for r in H if r["lab"] == "nhl fav value play"])
rd("hockey floor", [r for r in H if r["lab"] == "nhl floor"])
rd("hockey 💎", [r for r in H if r["lab"] == "nhl 💎 max play"])
rd("college hoops slot dog (1u)", [r for r in B if r["lab"] == "cbb slot dog"])
for u in (0.5, 1.0, 2.0, 3.0):
    rd(f"TIER {u:g}u, every rig", [r for R in (N, H, F, C, B) for r in R if r["now_u"] == u])
