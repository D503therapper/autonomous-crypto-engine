"""U3 - HOCKEY: where the bigger size earns MORE. The gated dogs (score 6+) the board posts (the Dog / the runner-up)
and every gated dog, by the UNCAPPED study stack (how much agrees), by the number of angles, the 💎 spot (rested dog,
the favorite on a back-to-back, score 8+), price, eras (old 2018-23 / mid 2023-25 / held 2025-26 / now)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ulib import *  # noqa
say = tee(__file__.replace(".py", ".out"))
R = rows("nhl")
for r in R:
    r["now_u"], r["lab"] = now_u(r); r["era"] = hlib.era(r["date"])
dogs = [r for r in R if 100 <= r["odds"] <= 350]
G = [r for r in dogs if r.get("dog_gate")]
B = [r for r in G if r.get("kind") in ("dog", "dogplay")]
def L(nm, rs, pool=None):
    a = line(nm, rs, say, pool=pool, w=50)
    if a and a["n"] >= 8:
        say("        eras: " + "  ".join(f"{e} {st(x)['w']}-{st(x)['n'] - st(x)['w']} {st(x)['roi']:+.0f}%" for e in ("old", "mid", "held", "now") for x in [[r for r in rs if r["era"] == e]] if x)
            + (f" | early n{len([r for r in rs if r['early']])} {st([r for r in rs if r['early']], key='early')['roi']:+.1f}%" if any(r["early"] for r in rs) else ""))
for nm, P in (("EVERY GATED DOG", G), ("THE BOARD'S GATED DOG / RUNNER-UP", B), ("... at +100..+150 (the 2u plays)", [r for r in B if r["odds"] <= 150 and r["now_u"] == 2])):
    say(f"\n== {nm} ({len(P)})")
    for lo, hi in ((6, 7), (7, 8), (8, 9), (9, 10), (10, 11), (11, 12), (12, 99)):
        L(f"uncapped stack+own {lo}..{hi}", [r for r in P if lo <= r["unc_score"] < hi], P)
    for t in (8, 9, 10, 11):
        L(f"uncapped {t}+", [r for r in P if r["unc_score"] >= t], P)
        L(f"   under {t}", [r for r in P if r["unc_score"] < t])
    say(" -- study-only stack (unc, without the own-read term)")
    for t in (8, 9, 10):
        L(f"study stack {t}+", [r for r in P if r["unc"] >= t], P)
    say(" -- number of angles for")
    for n in (2, 3, 4, 5, 6):
        L(f"npos {n}{'+' if n == 6 else ''}", [r for r in P if (r["npos"] == n if n < 6 else r["npos"] >= 6)], P)
    L("npos 5+ ", [r for r in P if r["npos"] >= 5], P)
    L("npos 5+ and uncapped 10+", [r for r in P if r["npos"] >= 5 and r["unc_score"] >= 10], P)
    L("uncapped 10+, +100..+150", [r for r in P if r["unc_score"] >= 10 and r["odds"] <= 150], P)
    L("uncapped 10+, +151..+199", [r for r in P if r["unc_score"] >= 10 and 150 < r["odds"] < 200], P)
    L("uncapped 10+, +200..", [r for r in P if r["unc_score"] >= 10 and r["odds"] >= 200], P)
    L("uncapped 10+, own read 6c+ over (the 12/22 cap)", [r for r in P if r["unc_score"] >= 10 and (r.get("edge_own") or 0) >= 0.06], P)
    L("uncapped 10+, road", [r for r in P if r["unc_score"] >= 10 and not r["home"]], P)
    L("uncapped 10+, home", [r for r in P if r["unc_score"] >= 10 and r["home"]], P)
say("\n== THE 💎 SPOT (rested dog, the favorite on a back-to-back, score 8+, the gated Dog)")
M = [r for r in R if max_spot(r)]
L("the spot as live (36h rested)", M, B)
L("   ... uncapped 10+", [r for r in M if r["unc_score"] >= 10], B)
L("   ... uncapped under 10", [r for r in M if r["unc_score"] < 10], B)
S = [r for r in G if r["x"].get("rested_vs_b2b") and r["dog_score"] >= 8]
L("every gated dog on the spot (any kind)", S, G)
T = [r for r in B if r["unc_score"] >= 10]
L("uncapped 10+ on the board, NOT the 💎 spot", [r for r in T if not max_spot(r)], B)
L("uncapped 10+ on the board, b2b spot or not: rested_vs_b2b", [r for r in T if r["x"].get("rested_vs_b2b")], B)
L("uncapped 10+ on the board, no b2b spot", [r for r in T if not r["x"].get("rested_vs_b2b")], B)
say("\n== what is in a 10+ stack: the parts, how often")
from collections import Counter
c = Counter(k for r in T for k, v in r["parts"].items() if k != "_uncapped" and v > 0)
for k, n in c.most_common(25):
    say(f"   {k:30s} {n:3d} of {len(T)}")
say("  seasons 10+: " + " ".join(f"{s}:{st(x)['w']}-{st(x)['n']-st(x)['w']}" for s in sorted({r['sea'] for r in T}) for x in [[r for r in T if r['sea'] == s]]))
