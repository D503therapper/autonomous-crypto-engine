"""12/28 - THE WEEKLY SIZING + EDGES REVIEW - S8: THE ONE KIND LEFT ON THE RIGS THAT LOSES IN BOTH HALVES - the daily
floor's COLLEGE FOOTBALL dog after the 12/28 wiring (units_1228/u6: 49-93, -13.3%, held out -10.1%). The college dogs
at a study part of 4+ went to the Dog of the Day on 12/28; what is left on the floor was never cut by anything.
winners_1228 gave the NFL floor a gate on the study part (2+); it never asked college. The cuts are fixed before the
run: the study part (the NFL's own bar of 2, and 0), home / road, the price, the dog score.
Usage: python results/studies/weekly_1228/s8_cfb_floor.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "units_1228"))
from ulib import *  # noqa
say = tee(__file__.replace(".py", ".out"))
R = rows("ncaaf")
FL = [r for r in R if r.get("kind") == "floor"]
dogs = [r for r in R if 100 <= r["odds"] <= 350]


def L(nm, rs, pool=None):
    a = line(nm, rs, say, pool=pool, w=56)
    if a and a["n"] >= 8:
        s = [r for r in rs if r["sea"] == 2026]
        say("        " + (f"this season {st(s)['w']}-{st(s)['n'] - st(s)['w']} {st(s)['roi']:+.0f}%" if s else "this season -"))
    return a


L("every college football dog +100..+350 at the close", dogs)
L("the floor's college dog (the 12/28 rules in)", FL, dogs)
say("  flags: " + ", ".join(f"{k}={sum(1 for r in FL if r.get(k))}" for k in ("floor_skip", "fill", "good", "fighting", "own_beats", "dog_gate")))
say("== by the STUDY part of the dog score (the NFL floor's gate is 2+)")
for lo, hi in ((-99, 0), (0, 2), (2, 4), (4, 99)):
    L(f"   study part {lo}..{hi}", [r for r in FL if r["study"] is not None and lo <= r["study"] < hi], FL)
L("   study part under 2", [r for r in FL if r["study"] is not None and r["study"] < 2], FL)
L("   study part 2+", [r for r in FL if r["study"] is not None and r["study"] >= 2], FL)
L("   study part under 0", [r for r in FL if r["study"] is not None and r["study"] < 0], FL)
L("   study part 0+", [r for r in FL if r["study"] is not None and r["study"] >= 0], FL)
say("== home / road, the price, the score")
L("   home", [r for r in FL if r["home"] and not r.get("neutral")], FL); L("   road", [r for r in FL if not r["home"] and not r.get("neutral")], FL)
L("   neutral site", [r for r in FL if r.get("neutral")], FL)
for lo, hi in ((100, 150), (151, 199), (200, 350)):
    L(f"   +{lo}..+{hi}", [r for r in FL if lo <= r["odds"] <= hi], FL)
for lo, hi in ((-99, 0), (0, 3), (3, 99)):
    L(f"   dog score {lo}..{hi}", [r for r in FL if lo <= (r.get('dog_score') or 0) < hi], FL)
say("== the month (bowl season is what is left of this one)")
for nm, ms in (("Aug-Sep", ("08", "09")), ("Oct", ("10",)), ("Nov", ("11",)), ("Dec-Jan", ("12", "01"))):
    L("   " + nm, [r for r in FL if r["date"][5:7] in ms], FL)
say("== the money at ½u")
mline("the floor's college dog", FL, lambda r: 0.5, say)
mline("   study part 2+ only", [r for r in FL if (r["study"] or 0) >= 2], lambda r: 0.5, say)
mline("   road only", [r for r in FL if not r["home"]], lambda r: 0.5, say)
mline("   road AND study part 2+", [r for r in FL if not r["home"] and (r["study"] or 0) >= 2], lambda r: 0.5, say)
