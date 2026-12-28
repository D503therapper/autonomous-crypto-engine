"""H2 - HOCKEY: the cells a rule could stand on, at the CLOSE and at the EARLY price (what the 8 AM board bets),
old / mid / held / now, seasons, placebo, a point worse."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hlib import *

R = load("nhl")
for r in R:
    r["early"] = early_dec(r)
    r["unc"] = (r.get("parts") or {}).get("_uncapped", r.get("dog_score"))
    r["wgap"] = (r["w_p"] - pm(r)) * 100 if r.get("w_p") is not None else None
dogs = [r for r in R if 100 <= r["odds"] <= 350 and r.get("dog_score") is not None]
favs = [r for r in R if r["odds"] < 0 and r.get("wgap") is not None]
band = [r for r in favs if -150 <= r["odds"] <= -101]


def both(name, rs, pool=None):
    a = line(name, rs)
    e = [r for r in rs if r["early"]]
    if e:
        o = st(e, key="early")
        o1 = st(e, 1.0, key="early")
        hs = "  ".join(f"{h} {st([r for r in e if r['era'] == h], key='early')['roi']:+6.1f}% n{len([r for r in e if r['era'] == h]):<4d}"
                       for h in ("old", "mid", "held", "now") if any(r["era"] == h for r in e))
        print(f"      at the EARLY price: {o['w']}-{o['n'] - o['w']} {o['roi']:+.1f}% | {hs} | 1pt worse {o1['roi']:+.1f}%")
    if pool is not None and rs:
        print(f"      placebo: a random {len(rs)} of the pool ({len(pool)}) as good {placebo(rs, pool)} of 2,000")
    return a


print(f"hockey rows {len(R)}: dogs {len(dogs)}, favorites {len(favs)}, in the band -150..-101 {len(band)}")
print("\n== A. DOGS by score (the gate is 6) ==")
for lo, hi in ((0, 3), (3, 6), (6, 99)):
    both(f"score {lo}..{hi}", [r for r in dogs if lo <= r["dog_score"] < hi], dogs)
print("\n== B. GATED DOGS (6+) by the UNCAPPED stack, and by price ==")
gate = [r for r in dogs if r["dog_score"] >= 6]
both("gated, uncapped under 9", [r for r in gate if r["unc"] < 9], gate)
both("gated, uncapped 9+", [r for r in gate if r["unc"] >= 9], gate)
both("gated +100..+150, uncapped under 9", [r for r in gate if r["unc"] < 9 and r["odds"] <= 150])
both("gated +100..+150, uncapped 9+", [r for r in gate if r["unc"] >= 9 and r["odds"] <= 150])
both("gated +151..+350", [r for r in gate if r["odds"] > 150])
both("score 3..6, uncapped 9+ (the cap bound it under the gate?)", [r for r in dogs if 3 <= r["dog_score"] < 6 and r["unc"] >= 9])
print("\n== C. the score 3..6 dogs (under the gate) by price / home ==")
mid = [r for r in dogs if 3 <= r["dog_score"] < 6]
both("3..6 +100..+150", [r for r in mid if r["odds"] <= 150], dogs)
both("3..6 +151..+199", [r for r in mid if 150 < r["odds"] < 200])
both("3..6 +200..+350", [r for r in mid if r["odds"] >= 200])
both("3..6 home", [r for r in mid if r.get("home")])
both("3..6 road", [r for r in mid if not r.get("home")])
both("4..6", [r for r in dogs if 4 <= r["dog_score"] < 6], dogs)
both("5..6", [r for r in dogs if 5 <= r["dog_score"] < 6], dogs)
print("\n== D. FAVORITES by the weighed read's gap (the dog across scores under 0) ==")
both("fav, any price, gap 3+", [r for r in favs if r["wgap"] >= 3], favs)
both("fav -150..-101, gap 2..3", [r for r in band if 2 <= r["wgap"] < 3], band)
both("fav -150..-101, gap 3+", [r for r in band if r["wgap"] >= 3], band)
both("fav -150..-101, gap 3+ home", [r for r in band if r["wgap"] >= 3 and r.get("home")])
both("fav -150..-101, gap 3+ road", [r for r in band if r["wgap"] >= 3 and not r.get("home")])
both("fav -150..-121, gap 3+", [r for r in band if r["wgap"] >= 3 and r["odds"] <= -121])
both("fav -120..-101, gap 3+", [r for r in band if r["wgap"] >= 3 and r["odds"] > -121])
both("fav -199..-151, gap 3+", [r for r in favs if r["wgap"] >= 3 and -199 <= r["odds"] <= -151])
both("fav -150..-101, gap 4 (the cap)", [r for r in band if r["wgap"] >= 3.99], band)
both("fav -150..-101, gap under -1 (the dog across is liked)", [r for r in band if r["wgap"] < -1], band)
print("\n== E. WHAT THE BOARD MAKES OF IT (kind) ==")
for k in ("dog", "dogplay", "floor", "lock", "play"):
    both(f"kind {k}", [r for r in R if r.get("kind") == k])
both("kind dog, gated", [r for r in R if r.get("kind") == "dog" and r.get("dog_gate")])
both("kind dog, fallback", [r for r in R if r.get("kind") == "dog" and not r.get("dog_gate")])
both("kind floor, score 0..3", [r for r in R if r.get("kind") == "floor" and (r.get("dog_score") or 0) < 3])
both("kind floor, score 3+", [r for r in R if r.get("kind") == "floor" and (r.get("dog_score") or 0) >= 3])
both("kind lock, home", [r for r in R if r.get("kind") == "lock" and r.get("home")])
both("kind lock, road", [r for r in R if r.get("kind") == "lock" and not r.get("home")])
both("kind lock, gap 3+", [r for r in R if r.get("kind") == "lock" and (r.get("wgap") or 0) >= 3])
both("kind lock, gap under 3", [r for r in R if r.get("kind") == "lock" and (r.get("wgap") or 0) < 3])
both("band gap 3+ NOT already a board play", [r for r in band if r["wgap"] >= 3 and not r.get("kind")], band)
