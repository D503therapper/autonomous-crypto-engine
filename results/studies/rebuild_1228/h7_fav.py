"""H7 - THE HOCKEY FAVORITE VALUE PLAY. The favorite -150..-101 the live board posts: a real play (good - 53%+, a
named reason, never fighting), a lock / value tier, its weighed read VALUE_EDGE_MIN (a point) over the REAL price.
Does it earn 1u? And do the favorites the same read likes that the board turns away earn a play?
Also: the board's short gated dogs by the uncapped stack (the dose STUDY_CAP hides) - on the plays the board makes."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hlib import *

R = load("nhl")
for r in R:
    r["early"] = early_dec(r)
    r["unc"] = (r.get("parts") or {}).get("_uncapped", r.get("dog_score"))
    r["wgap"] = (r["w_p"] - pm(r)) * 100 if r.get("w_p") is not None else None
    r["marg"] = (r["w_p"] - 1 / r["dec"]) * 100 if r.get("w_p") is not None else None
band_all = [r for r in R if -150 <= r["odds"] <= -101]
band = [r for r in band_all if r["wgap"] is not None and not r.get("fighting")]
X = [r for r in band if r["marg"] >= 1.0]
P = [r for r in X if r["good"] and r["leg_tier"] in ("lock", "value")]
print("== the favorite value play ==")
line("POSTS TODAY (good + lock / value tier + a point over the price)", P, w=62)
e = [r for r in P if r["early"]]
print(f"      at the EARLY price: {s(st(e, key='early'))} | the same rows at the close {st(e)['roi']:+.1f}%")
print("      a random set of band favorites as good:", placebo(P, band_all), "of 2,000")
for sea in sorted({r["sea"] for r in P}):
    print(f"        {sea}: {s(st([r for r in P if r['sea'] == sea]))}")
line("  home", [r for r in P if r["home"]], w=62)
line("  road", [r for r in P if not r["home"]], w=62)
N = [r for r in X if r not in P]
line("TURNED AWAY (a point over the price, not a real play / a lean tier)", N, w=62)
print("      a random set of band favorites as good:", placebo(N, band_all), "of 2,000")
line("   ... 53-56%", [r for r in N if 0.53 <= r["p"] < 0.56], w=62)
line("   ... no named reason", [r for r in N if r["n_reasons"] == 0], w=62)
line("weighed read 3+ over the no-vig close, under a point over the price", [r for r in band if r["wgap"] >= 3 and r["marg"] < 1], w=62)
line("every band favorite the weighed read has 3+ over the no-vig close", [r for r in band if r["wgap"] >= 3], w=62)
print("\n== the dose on the plays the BOARD makes: the Dog / the runner-up, gated, +100..+150, by the uncapped stack ==")
B = [r for r in R if r.get("kind") in ("dog", "dogplay") and r.get("dog_gate") and r["odds"] <= 150]
line("every one", B)
for lo, hi in ((6, 7.5), (7.5, 9), (9, 10.5), (10.5, 12), (12, 99)):
    line(f"  uncapped {lo}..{hi}", [r for r in B if lo <= r["unc"] < hi])
line("  9+", [r for r in B if r["unc"] >= 9])
line("  under 9", [r for r in B if r["unc"] < 9])
print("  a random set of the board's short gated dogs as good as the 9+ ones:", placebo([r for r in B if r["unc"] >= 9], B), "of 2,000")
for sea in sorted({r["sea"] for r in B}):
    print(f"    {sea}  9+: {s(st([r for r in B if r['sea'] == sea and r['unc'] >= 9]))} | under 9: {s(st([r for r in B if r['sea'] == sea and r['unc'] < 9]))}")
G = [r for r in R if 100 <= r["odds"] <= 150 and (r.get("dog_score") or -9) >= 6]
for nm, sel in (("2018-23 (no weight was fit on a rig of these)", ("old",)), ("2023 on", ("mid", "held", "now"))):
    g = [r for r in G if r["era"] in sel]
    print(f"  every short gated dog, {nm}: 9+ {s(st([r for r in g if r['unc'] >= 9]))} | under 9 {s(st([r for r in g if r['unc'] < 9]))} | placebo {placebo([r for r in g if r['unc'] >= 9], g)} of 2,000")
print("\n== the floor's dogs by score ==")
F = [r for r in R if r.get("kind") == "floor"]
for lo, hi in ((-99, 0), (0, 3), (3, 99)):
    rs = [r for r in F if lo <= (r.get("dog_score") or 0) < hi]
    line(f"floor score {lo}..{hi}", rs)
    e = [r for r in rs if r["early"]]
    if e:
        print(f"      at the EARLY price: {s(st(e, key='early'))} | the same rows at the close {st(e)['roi']:+.1f}%")
print("\n== the price: the close against the EARLY look (points of implied chance; + = the market came to our side) ==")
import statistics
for era_ in ("old", "mid", "held", "now"):
    for nm, rs in (("gated dogs", [r for r in R if 100 <= r["odds"] <= 350 and (r.get("dog_score") or -99) >= 6]),
                   ("the favorite value play", P), ("every dog", [r for r in R if r["odds"] >= 100])):
        x = [(1 / r["dec"] - 1 / r["early"]) * 100 for r in rs if r["early"] and r["era"] == era_]
        if len(x) > 5:
            print(f"  {era_:5s} {nm:26s} n{len(x):5d} {statistics.mean(x):+.2f} pts (t {statistics.mean(x) / (statistics.pstdev(x) / len(x) ** .5):+.1f})"
                  + ("   <- the paid 8 AM look: no line-move weight in the score, the clean row" if era_ == "old" else ""))
