"""12/28 PICK WINNERS - THE NFL RULES, simulated on the replay rows: (1) the Dog gate on the STUDY part, (2) the floor's
NFL dog on the study part, (3) the Lock's gates. And the same three questions asked of college football."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wlib import *  # noqa
from collections import defaultdict
say = tee(__file__.replace(".py", ".out"))
for lg, pre in (("nfl", "nfl"), ("ncaaf", "cfb")):
    rows = load(pre)
    dogs = [r for r in rows if 100 <= r["odds"] <= 350 and r.get("dog_score") is not None and r.get("dog_base") is not None]
    favs = [r for r in rows if -150 <= r["odds"] <= -101]
    for r in dogs:
        r["study"] = round(r["dog_score"] - r["dog_base"], 2)
    say(f"\n################ {lg.upper()}")
    say("== (1) THE DOG GATE ON THE STUDY PART - which other gate rules still earn their place")
    for k in (4, 5):
        S = [r for r in dogs if r["study"] >= k]
        line(f"study {k}+", S, say, pool=dogs)
        line(f"  not a trap", [r for r in S if not r.get("trap")], say, pool=dogs)
        line(f"  a trap", [r for r in S if r.get("trap")], say)
        line(f"  not fighting", [r for r in S if not r.get("fighting")], say, pool=dogs)
        line(f"  fighting (own read far under / money against)", [r for r in S if r.get("fighting")], say)
        line(f"  old own read over the price (edge_own > 0)", [r for r in S if (r.get("edge_own") or 0) > 0], say)
        line(f"  old own read NOT over the price", [r for r in S if (r.get("edge_own") or 0) <= 0], say)
        line(f"  the line ran away 2+ pts (drift)", [r for r in S if (r.get("drift") or 0) >= 0.02], say)
        line(f"  a named reason", [r for r in S if r.get("n_reasons")], say); line(f"  no named reason", [r for r in S if not r.get("n_reasons")], say)
        line(f"  'good' (a real play)", [r for r in S if r.get("good")], say); line(f"  not 'good'", [r for r in S if not r.get("good")], say)
        N = [r for r in S if not r.get("trap") and not r.get("fighting")]
        line(f"  => THE GATE: study {k}+, not a trap, not fighting", N, say, pool=dogs)
        byd = defaultdict(list)
        for r in N:
            byd[r["date"]].append(r)
        best = [max(v, key=lambda r: (r["study"], r["dog_score"])) for v in byd.values()]
        line(f"     the Dog of the Day it makes (best study part a day)", best, say, pool=dogs)
        line(f"       +100..+150", [r for r in best if r["odds"] <= 150], say); line(f"       +151..+199", [r for r in best if 150 < r["odds"] < 200], say)
        line(f"       +200..+350", [r for r in best if r["odds"] >= 200], say)
        line(f"       home", [r for r in best if r["home"]], say); line(f"       road", [r for r in best if not r["home"]], say)
        rest = [r for r in N if r not in best]
        line(f"     the runner-ups (every other gated dog that day)", rest, say)
        for nm, sz in (("1u flat", lambda r: 1.0), ("2u at +150 or shorter, ½u past (today's sizes)", lambda r: 2.0 if r["odds"] <= 150 else 0.5),
                       ("1u at +199 or shorter, ½u at +200+", lambda r: 1.0 if r["odds"] < 200 else 0.5)):
            seq = sorted(best, key=lambda r: r["date"])
            u = [sz(r) * flat(r) for r in seq]
            say(f"     the Dog sized {nm:48s}: {sum(u):+.1f}u on {sum(sz(r) for r in seq):.1f}u, worst stretch {worst(u):.1f}u, "
                f"A {sum(sz(r) * flat(r) for r in seq if r['half'] == 'A'):+.1f}u / B {sum(sz(r) * flat(r) for r in seq if r['half'] == 'B'):+.1f}u")
    say("== (2) THE FLOOR'S DOG")
    F = [r for r in rows if r.get("kind") == "floor" and "study" in r]
    line("the floor today", F, say, pool=dogs)
    for lo, hi in ((-99, 0), (0, 2), (2, 99)):
        line(f"  study part {lo}..{hi}", [r for r in F if lo <= r["study"] < hi], say)
    line("  study 2+ road", [r for r in F if r["study"] >= 2 and not r["home"]], say); line("  study 2+ home", [r for r in F if r["study"] >= 2 and r["home"]], say)
    line("  study under 2, road", [r for r in F if r["study"] < 2 and not r["home"]], say)
    line("every dog, study 2+, not a trap, not fighting", [r for r in dogs if r["study"] >= 2 and not r.get("trap") and not r.get("fighting")], say, pool=dogs)
    line("   road", [r for r in dogs if r["study"] >= 2 and not r.get("trap") and not r.get("fighting") and not r["home"]], say, pool=dogs)
    line("   home", [r for r in dogs if r["study"] >= 2 and not r.get("trap") and not r.get("fighting") and r["home"]], say, pool=dogs)
    say("== (3) THE LOCK (lock-grade favorites -150..-101: leg_tier lock, good, not a trap)")
    LG = [r for r in favs if r.get("leg_tier") == "lock" and r.get("good") and not r.get("trap")]
    g = lambda r: (r["w_p"] if r.get("w_p") is not None else r["p"]) - pm(r)
    line("lock-grade", LG, say, pool=favs)
    line("  weighed read under 5 pts over the close", [r for r in LG if g(r) < 0.05], say, pool=favs)
    line("  weighed read 5+ pts over the close", [r for r in LG if g(r) >= 0.05], say, pool=favs)
    line("  weighed read 2..5 over the close", [r for r in LG if 0.02 <= g(r) < 0.05], say, pool=favs)
    line("  thin AND weighed read under 5 over", [r for r in LG if g(r) < 0.05 and (r.get("edge_own") or 0) < 0.03], say, pool=favs)
    line("  raw own under 12 pts over the close", [r for r in LG if r["raw_own"] - pm(r) < 0.12], say, pool=favs)
    line("  raw own 12+ pts over the close", [r for r in LG if r["raw_own"] - pm(r) >= 0.12], say, pool=favs)
    line("every small favorite, weighed read 5+ over the close", [r for r in favs if r.get("w_p") is not None and g(r) >= 0.05], say, pool=favs)
    line("every small favorite, raw own 12+ over the close", [r for r in favs if r["raw_own"] - pm(r) >= 0.12], say, pool=favs)
    line("every favorite (any price), weighed read 5+ over the close", [r for r in rows if r["odds"] < 0 and r.get("w_p") is not None and g(r) >= 0.05], say)
    for nm, f_ in (("the line ran TO it 2+ pts (drift <= -0.02)", lambda r: (r.get("drift") or 0) <= -0.02), ("the line ran AWAY 2+ pts", lambda r: (r.get("drift") or 0) >= 0.02),
                   ("the line flat", lambda r: abs(r.get("drift") or 0) < 0.02)):
        line(f"lock-grade, {nm}", [r for r in LG if f_(r)], say)
