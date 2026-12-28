"""U5 - THE 1u AND 2u TIERS, sport by sport: does a ½u play on a strong angle earn 1u, does a 1u play earn 2u, is a
2u play on nothing? The key is fixed before the tables: SEVERAL ANGLES AGREEING = the study part at / over the kind's
gate with 2+ (hockey 3+) separate angles for the side and none against (dogs); for a favorite, the weighed read 3+
points over the real price with 2+ named reasons."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ulib import *  # noqa
say = tee(__file__.replace(".py", ".out"))
def L(nm, rs, pool=None, w=58):
    a = line(nm, rs, say, pool=pool, w=w)
    if a and a["n"] >= 10:
        s26 = [r for r in rs if r["sea"] == 2026]; e = [r for r in rs if r["early"]]
        say("        " + (f"this season {st(s26)['w']}-{st(s26)['n'] - st(s26)['w']} {st(s26)['roi']:+.0f}%" if s26 else "this season -")
            + (f" | early n{len(e)} {st(e, key='early')['roi']:+.1f}% (close {st(e)['roi']:+.1f}%)" if len(e) >= 10 else ""))
    return a
D = {}
for lg in ("nhl", "nba", "ncaab", "nfl", "ncaaf"):
    D[lg] = rows(lg)
    for r in D[lg]:
        r["now_u"], r["lab"] = now_u(r)
        r["sn"] = (r["unc"] - (r["parts"].get("drift") or 0)) if r.get("unc") is not None else None

R = D["nhl"]; say("\n################ HOCKEY")
F = [r for r in R if r["lab"] == "nhl fav value play"]; band = [r for r in R if -150 <= r["odds"] <= -101]
say("== the favorite value play (1u from 12/29): does a cell earn 2u?")
L("every one", F, band)
for lo, hi in ((1, 2), (2, 3), (3, 5), (5, 99)):
    L(f"  weighed read {lo}..{hi} over the real price", [r for r in F if lo <= r["marg"] < hi], F)
for n in (1, 2, 3):
    L(f"  named reasons {n}{'+' if n == 3 else ''}", [r for r in F if (r["n_reasons"] == n if n < 3 else r["n_reasons"] >= 3)], F)
L("  SEVERAL AGREEING: 3+ over the price and 2+ reasons", [r for r in F if r["marg"] >= 3 and r["n_reasons"] >= 2], F)
L("  home", [r for r in F if r["home"]], F); L("  road", [r for r in F if not r["home"]], F)
say("== the floor (½u): does a cell earn 1u?")
FL = [r for r in R if r["lab"] == "nhl floor"]
L("every one", FL)
for lo, hi in ((-99, 0), (0, 3), (3, 4.5), (4.5, 6), (6, 99)):
    L(f"  dog score {lo}..{hi}", [r for r in FL if lo <= r["dog_score"] < hi], FL)
L("  SEVERAL AGREEING: 3+ angles for, none against", [r for r in FL if r["npos"] >= 3 and r["nneg"] == 0], FL)
L("  2+ for, none against", [r for r in FL if r["npos"] >= 2 and r["nneg"] == 0], FL)
L("  stack 6+ (ungated on the own read)", [r for r in FL if r["sn"] >= 6], FL)
say("== the gated Dog / runner-up at +151..+199 (½u)")
G = [r for r in R if r.get("dog_gate") and r.get("kind") in ("dog", "dogplay") and 150 < r["odds"] < 200 and (r.get("edge_own") or 0) < 0.06]
L("every one", G)
for lo, hi in ((0, 7), (7, 8.5), (8.5, 10), (10, 99)):
    L(f"  stack {lo}..{hi}", [r for r in G if lo <= r["sn"] < hi], G)
L("  road", [r for r in G if not r["home"]], G); L("  home", [r for r in G if r["home"]], G)
say("== the fallback Dog (½u)"); L("every one", [r for r in R if r["lab"] == "nhl fallback Dog"], [r for r in R if 100 <= r["odds"] <= 150])
say("== the 2u gated plays at +100..+150 that are no 💎: is any of it on nothing?")
S = [r for r in R if r["now_u"] == 2 and r["lab"] != "nhl 💎 max play" and r["sn"] < 10]
L("every one", S)
L("  1-2 angles for", [r for r in S if r["npos"] <= 2], S); L("  3 angles", [r for r in S if r["npos"] == 3], S); L("  4+ angles", [r for r in S if r["npos"] >= 4], S)
L("  at least one angle against", [r for r in S if r["nneg"] >= 1], S); L("  none against", [r for r in S if r["nneg"] == 0], S)
L("  home", [r for r in S if r["home"]], S); L("  road", [r for r in S if not r["home"]], S)

R = D["nba"]; say("\n################ THE NBA")
F = [r for r in R if r.get("kind") == "nbafav"]; band = [r for r in R if -150 <= r["odds"] <= -101]
say("== the favorite play (1u): does a cell earn 2u?")
L("every one", F, band)
for lo, hi in ((0, 2), (2, 4), (4, 99)):
    L(f"  favorite weights (nba_w) {lo}..{hi}", [r for r in F if lo <= (r.get("nba_w") or 0) < hi], F)
for n in (1, 2, 3):
    L(f"  named reasons {n}{'+' if n == 3 else ''}", [r for r in F if (r["n_reasons"] == n if n < 3 else r["n_reasons"] >= 3)], F)
L("  weighed read 3+ over the real price", [r for r in F if (r["marg"] or 0) >= 3], F)
L("  SEVERAL AGREEING: 3+ over the price and 2+ reasons", [r for r in F if (r["marg"] or 0) >= 3 and r["n_reasons"] >= 2], F)
say("== the Dog of the Day (gate 3; ½u): does a cell earn 1u?")
Dg = [r for r in R if r.get("kind") == "dog"]; dogs = [r for r in R if 100 <= r["odds"] <= 199]
L("every one", Dg, dogs)
for lo, hi in ((3, 4), (4, 5), (5, 6.01), (6.01, 99)):
    L(f"  dog score {lo}..{hi}", [r for r in Dg if lo <= r["dog_score"] < hi], Dg)
L("  SEVERAL AGREEING: 2+ angles for, none against", [r for r in Dg if r["npos"] >= 2 and r["nneg"] == 0], Dg)
L("  3+ angles for", [r for r in Dg if r["npos"] >= 3], Dg)
L("  +100..+150", [r for r in Dg if r["odds"] <= 150], Dg); L("  +151..+199", [r for r in Dg if r["odds"] > 150], Dg)
L("  the last 3 seasons (2024-25 on)", [r for r in Dg if r["sea"] >= 2024])
mline("the NBA Dog at ½u", Dg, lambda r: 0.5, say); mline("the NBA Dog at 1u", Dg, lambda r: 1.0, say)

R = D["ncaab"]; say("\n################ COLLEGE HOOPS (three seasons on today's code; A = 2024-25, B = 2025-27)")
SL = [r for r in R if r.get("kind") == "ncaabplay" and r["odds"] >= 100]; dogs = [r for r in R if 100 <= r["odds"] <= 350]
say("== the dog slot (1u): does a cell earn 2u?")
L("every one", SL, dogs)
rp = lambda r: r.get("read_parts") or {}
L("  the ratings alone (weights 0, knowledge 0) - ONE factor", [r for r in SL if not (rp(r).get("weights") or 0) > 0 and not (rp(r).get("knowledge") or 0) > 0], SL)
L("  SEVERAL AGREEING: the ratings + a study weight or a knowledge fact", [r for r in SL if (rp(r).get("ratings") or 0) > 0 and ((rp(r).get("weights") or 0) > 0 or (rp(r).get("knowledge") or 0) > 0)], SL)
L("  all three (ratings, weights, knowledge)", [r for r in SL if (rp(r).get("ratings") or 0) > 0 and (rp(r).get("weights") or 0) > 0 and (rp(r).get("knowledge") or 0) > 0], SL)
for lo, hi in ((3, 4), (4, 5), (5, 6), (6, 99)):
    L(f"  dog read {lo}..{hi}", [r for r in SL if lo <= (r.get("dog_read") or 0) < hi], SL)
L("  +100..+150", [r for r in SL if r["odds"] <= 150], SL); L("  +151..+199", [r for r in SL if 150 < r["odds"] < 200], SL); L("  +200..+350", [r for r in SL if r["odds"] >= 200], SL)
L("  the raw own read 6c+ over the price (the 12/22 cap, ½u)", [r for r in SL if (r.get("edge_own") or 0) >= 0.06], SL)
say("== the 💎 max play (the favorite -150..-101 Lock-grade on the weighed read)")
M = [r for r in R if cbb_max(r)]; band = [r for r in R if -150 <= r["odds"] <= -101]
L("every side that passes", M, band)
L("  the ones the rig's board posted", [r for r in M if r.get("kind") in ("lock", "play")], band)
L("  both teams 10+ games", [r for r in M if min(r.get("games_in") or 99, r.get("opp_games_in") or 99) >= 10], band)
L("  under 10 games", [r for r in M if min(r.get("games_in") or 99, r.get("opp_games_in") or 99) < 10], band)
for lo, hi in ((0, 2), (2, 4), (4, 99)):
    L(f"  weighed read {lo}..{hi} over the real price", [r for r in M if lo <= r["marg"] < hi], M)

for lg, nm in (("nfl", "THE NFL"), ("ncaaf", "COLLEGE FOOTBALL")):
    R = D[lg]; say(f"\n################ {nm}")
    dogs = [r for r in R if 100 <= r["odds"] <= 350]
    P = [r for r in R if r.get("kind") in ("dog", "dogplay")]
    say("== the Dog / the runner-up")
    L("every one", P, dogs)
    L("  SEVERAL AGREEING: 2+ angles for, none against", [r for r in P if r["npos"] >= 2 and r["nneg"] == 0], P)
    L("     ... +100..+199", [r for r in P if r["npos"] >= 2 and r["nneg"] == 0 and r["odds"] < 200], P)
    L("     ... +100..+150", [r for r in P if r["npos"] >= 2 and r["nneg"] == 0 and r["odds"] <= 150], P)
    L("  the rest", [r for r in P if not (r["npos"] >= 2 and r["nneg"] == 0)], P)
    L("  the raw own read 6c+ over the price (the 12/22 cap, ½u)", [r for r in P if (r.get("edge_own") or 0) >= 0.06], P)
    L("  +200..+350 (the 12/22 cap, ½u)", [r for r in P if r["odds"] >= 200], P)
    L("     ... road", [r for r in P if r["odds"] >= 200 and not r["home"]], P)
    for lab in sorted({r["lab"] for r in R if r["lab"]}):
        L(f"  {lab}", [r for r in R if r["lab"] == lab])
    say("== the floor (½u)")
    FL = [r for r in R if r.get("kind") == "floor"]
    L("every one", FL, dogs); L("  2+ angles for, none against", [r for r in FL if r["npos"] >= 2 and r["nneg"] == 0], FL)
    say("== the Lock")
    LK = [r for r in R if r.get("kind") == "lock"]
    L("every one", LK)
    L("  weighed read 3+ over the real price, 2+ reasons", [r for r in LK if (r["marg"] or 0) >= 3 and r["n_reasons"] >= 2], LK)
