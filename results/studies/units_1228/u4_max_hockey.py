"""U4 - THE HOCKEY 💎 MAX PLAY AT 3u (the owner, 12/28: "Max play is 3 units"): which spot earns the label.
(a) the spot it has: the gated Dog, rested (a night off), the favorite on a back-to-back, a dog score of 8+.
(b) THE STACK: the gated Dog / runner-up whose study angles, BEFORE the cap and WITHOUT the line-move points (the replay's
    line move has seen the close; live it reads open -> 8 AM), add to 10+ - several things agreeing.
Never at +200 or longer, never a dog the raw own read is 6c+ over (the 12/22 caps hold a play to ½u - a 💎 is 3u)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ulib import *  # noqa
say = tee(__file__.replace(".py", ".out"))
R = rows("nhl")
for r in R:
    r["now_u"], r["lab"] = now_u(r); r["era"] = hlib.era(r["date"])
    r["sn"] = (r["unc"] - (r["parts"].get("drift") or 0)) if r["unc"] is not None else None
B = [r for r in R if r.get("dog_gate") and r.get("kind") in ("dog", "dogplay") and 100 <= r["odds"] <= 350]
OK = [r for r in B if r["odds"] < 200 and (r.get("edge_own") or 0) < 0.06]      # where a 💎 may sit
def L(nm, rs, pool=None, w=56):
    a = line(nm, rs, say, pool=pool, w=w)
    if a and a["n"] >= 8:
        say("        eras: " + "  ".join(f"{e} {st(x)['w']}-{st(x)['n'] - st(x)['w']} {st(x)['roi']:+.0f}%" for e in ("old", "mid", "held", "now") for x in [[r for r in rs if r["era"] == e]] if x)
            + (f" | early n{len([r for r in rs if r['early']])} {st([r for r in rs if r['early']], key='early')['roi']:+.1f}%" if any(r["early"] for r in rs) else ""))
    return a
say(f"the board's gated Dog / runner-up: {len(B)}; where a 💎 may sit (under +200, the own read not 6c+ over): {len(OK)}")
L("every gated Dog / runner-up a 💎 may sit on", OK)
say("\n== (b) THE STACK without the line-move points, among them")
for lo, hi in ((0, 6), (6, 7), (7, 8), (8, 9), (9, 10), (10, 11), (11, 12), (12, 99)):
    L(f"stack {lo}..{hi}", [r for r in OK if lo <= r["sn"] < hi], OK)
for t in (8, 9, 10, 11):
    L(f"stack {t}+", [r for r in OK if r["sn"] >= t], OK); L(f"   under {t}", [r for r in OK if r["sn"] < t])
S10 = [r for r in OK if r["sn"] >= 10]
say("  10+ by season: " + " ".join(f"{s}:{st(x)['w']}-{st(x)['n']-st(x)['w']}" for s in sorted({r['sea'] for r in S10}) for x in [[r for r in S10 if r['sea'] == s]]))
say("  under 10 by season (roi): " + " ".join(f"{s}:{st(x)['roi']:+.0f}%" for s in sorted({r['sea'] for r in OK}) for x in [[r for r in OK if r['sea'] == s and r['sn'] < 10]] if x))
say("  10+ by season (roi):      " + " ".join(f"{s}:{st(x)['roi']:+.0f}%" for s in sorted({r['sea'] for r in S10}) for x in [[r for r in S10 if r['sea'] == s]]))
L("stack 10+, +100..+150", [r for r in S10 if r["odds"] <= 150], OK); L("stack 10+, +151..+199", [r for r in S10 if r["odds"] > 150], OK)
L("stack 10+, the Dog", [r for r in S10 if r["kind"] == "dog"], OK); L("stack 10+, the runner-up", [r for r in S10 if r["kind"] == "dogplay"], OK)
L("stack 10+, road", [r for r in S10 if not r["home"]], OK); L("stack 10+, home", [r for r in S10 if r["home"]], OK)
L("stack 10+, 5+ angles for", [r for r in S10 if r["npos"] >= 5], OK); L("stack 10+, under 5 angles", [r for r in S10 if r["npos"] < 5], OK)
L("stack 10+ WITH the line move counted (the live read may add it)", [r for r in OK if r["unc"] >= 10], OK)
L("   ... 10+ only with the line-move points", [r for r in OK if r["unc"] >= 10 and r["sn"] < 10], OK)
say("  against EVERY hockey dog +100..+199:", placebo(S10, [r for r in R if 100 <= r["odds"] < 200]), "of 2,000;  against the 2u short gated plays:",
    placebo(S10, [r for r in OK if r["odds"] <= 150]), "of 2,000")
say("\n== (a) THE SPOT IT HAS")
M = [r for r in R if max_spot(r)]
L("the b2b spot (rested, score 8+), every price", M, B)
Mo = [r for r in M if r in OK]
L("   ... where a 💎 may sit", Mo, OK)
L("   ... and stack 10+", [r for r in Mo if r["sn"] >= 10], OK); L("   ... and stack under 10", [r for r in Mo if r["sn"] < 10], OK)
L("stack 10+, not the b2b spot", [r for r in S10 if r not in M], OK)
U = [r for r in OK if r in M or r["sn"] >= 10]
say("\n== THE LABEL: the b2b spot OR the stack 10+")
L("either", U, OK); L("neither (the 2u / ½u gated plays left)", [r for r in OK if r not in U])
L("   ... neither, +100..+150 (stay 2u)", [r for r in OK if r not in U and r["odds"] <= 150]); L("   ... neither, +151..+199 (stay ½u)", [r for r in OK if r not in U and r["odds"] > 150])
say("\n== the size: a quarter of Kelly (1u = 1% of the roll)")
import math
for nm, rs in (("the b2b spot", Mo), ("the stack 10+", S10), ("either", U)):
    n = len(rs); p = sum(r["y"] for r in rs) / n; b = sum(r["dec"] - 1 for r in rs) / n; se = math.sqrt(p * (1 - p) / n)
    q = lambda pp: max(0.0, (pp * (b + 1) - 1) / b) * 25
    say(f"  {nm:14s} n{n} won {p:.3f} avg +{100 * b:.0f}: at the estimate {q(p):.1f}u, 1 se under {q(p - se):.1f}u, 1.5 se {q(p - 1.5 * se):.1f}u, 2 se {q(p - 2 * se):.1f}u; "
        f"B half alone 1.5 se: " + (lambda x: f"{max(0.0, ((sum(r['y'] for r in x) / len(x) - 1.5 * math.sqrt(.25 / len(x))) * (b + 1) - 1) / b) * 25:.1f}u")([r for r in rs if r["half"] == "B"]))
say("\n== the money: the label at 3u against today's sizes, the same plays")
for nm, rs in (("the b2b spot", Mo), ("the stack 10+", S10), ("either", U), ("... a season 2023 on", [r for r in U if r["sea"] >= 2023])):
    mline(f"{nm}: as sized today", rs, lambda r: r["now_u"], say); mline(f"{nm}: at 3u", rs, lambda r: 3.0, say)
