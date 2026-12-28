"""12/28 - THE WEEKLY SIZING + EDGES REVIEW - S3: THE NBA QUESTIONS, on the rig the 12/28 wiring builds (winners_1228's
AFTER rows through units_1228/ulib.py - nine seasons at the close, the gate of 3 in; A = 2018-22, B = 2023-26).
(1) The queued 12/27 question: the 🏀 NBA favorite play at 1u - does the step from ½u stand (units_1228 asked 2u, not 1u)?
(2) The NBA floor one loss from its judge (6-13 at 19 of 20): what is left in it after the gate of 3, band by band -
    where is the kind's best cell (the owner, 12/27: a kind is never cut, it goes to its best-cell gate)?
(3) The 12/24 note: the NBA dog on a 12+ game slate, home against road (live the home half 9-27).
Usage: python results/studies/weekly_1228/s3_nba.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "units_1228"))
from ulib import *  # noqa
say = tee(__file__.replace(".py", ".out"))
R = rows("nba")
for r in R:
    r["now_u"], r["lab"] = after_u(r)


def L(nm, rs, pool=None, w=60):
    a = line(nm, rs, say, pool=pool, w=w)
    if a and a["n"] >= 8:
        s = [r for r in rs if r["sea"] == 2026]
        e = [r for r in rs if r["early"]]
        say("        " + (f"this season {st(s)['w']}-{st(s)['n'] - st(s)['w']} {st(s)['roi']:+.0f}%" if s else "this season -")
            + (f" | ESPN's open n{len(e)} {st(e, key='early')['roi']:+.1f}% (the same rows at the close {st(e)['roi']:+.1f}%)" if len(e) >= 10 else ""))
    return a


say("################ (1) THE NBA FAVORITE PLAY AT 1u")
F = [r for r in R if r.get("kind") == "nbafav"]
band = [r for r in R if -150 <= r["odds"] <= -101]
half = [r for r in R if r["now_u"] == 0.5]
L("the favorite play as it posts", F, band)
L("every NBA favorite -150..-101 (its pool)", band)
L("every NBA ½u play on the rig (the tier under it)", half)
L("   ... the thin Dog (gate 3)", [r for r in half if r["lab"] == "nba Dog, thin"])
L("   ... the NBA floor", [r for r in half if r["lab"] == "nba floor"])
L("   ... the general floor's NBA dogs", [r for r in half if r["lab"] == "nba (general floor)"])
say("  by season (flat):")
by = defaultdict(list)
for r in F:
    by[r["sea"]].append(r)
say("    " + "  ".join(f"{s}: {st(v)['w']}-{st(v)['n'] - st(v)['w']} {st(v)['roi']:+.0f}%" for s, v in sorted(by.items())))
say("  the money, the NBA board with the favorite play at ...")
for u in (0.5, 1.0, 2.0):
    mline(f"   {u:g}u", R, lambda r, u=u: (u if r.get("kind") == "nbafav" else r["now_u"]), say)
mline("   the play alone at 1u", F, lambda r: 1.0, say)
mline("   the extra ½u (1u against ½u)", F, lambda r: 0.5, say)
say("  the two weights it stands on (nba_w's parts are not on the row; the 12/27 daily S2 read the pool: 283-190, +4.4%)")
for nm, fn in (("home", lambda r: r["home"]), ("road", lambda r: not r["home"]), ("-150..-126", lambda r: r["odds"] <= -126), ("-125..-101", lambda r: r["odds"] > -126)):
    L("   " + nm, [r for r in F if fn(r)], F)

say("\n################ (2) THE NBA FLOOR AFTER THE GATE OF 3 (live 6-13 at 19 of its 20; off under 35% won)")
FL = [r for r in R if r.get("kind") == "nbafloor"]
dogs = [r for r in R if 100 <= r["odds"] <= 199]
L("every NBA floor play on the rig (the gate of 3 in)", FL, dogs)
for lo, hi in ((-99, 0.01), (0.01, 1), (1, 2), (2, 3), (3, 99)):
    L(f"   dog score {lo}..{hi}", [r for r in FL if lo <= (r.get('dog_score') or 0) < hi], FL)
L("   score 2+", [r for r in FL if (r.get("dog_score") or 0) >= 2], FL)
L("   score under 2", [r for r in FL if (r.get("dog_score") or 0) < 2], FL)
L("   home", [r for r in FL if r["home"]], FL); L("   road", [r for r in FL if not r["home"]], FL)
L("   +100..+150", [r for r in FL if r["odds"] <= 150], FL); L("   +151..+199", [r for r in FL if r["odds"] > 150], FL)
L("   1+ angle for, none against", [r for r in FL if r["npos"] >= 1 and r["nneg"] == 0], FL)
L("   an angle against", [r for r in FL if r["nneg"] >= 1], FL)
G = [r for r in R if r.get("kind") in ("dog", "nbafloor") and (r.get("dog_score") or 0) >= 3]
L("the day's best NBA dog at 3+ whatever its label (the Dog's cell)", G, dogs)
mline("  the floor at ½u", FL, lambda r: 0.5, say)
say("  the live 19 against this cell: 6 wins where the prices expected 7.9 (z -0.87); a 43% cell (the rig's rate) expects 8.2 of 19 - 6 or fewer about 1 time in 5")

say("\n################ (3) THE NBA DOG ON A 12+ GAME SLATE, HOME AGAINST ROAD (the built +2; live 37-45, the home half 9-27)")
S = [r for r in R if 100 <= r["odds"] <= 350 and (r["x"].get("slate") or 0) >= 12]
alld = [r for r in R if 100 <= r["odds"] <= 350]
L("every NBA dog +100..+350", alld)
L("on a 12+ game slate", S, alld)
L("   home", [r for r in S if r["home"]], S); L("   road", [r for r in S if not r["home"]], S)
P = [r for r in S if r["now_u"]]
L("   the ones the board posts", P, S); L("      home", [r for r in P if r["home"]], P); L("      road", [r for r in P if not r["home"]], P)
