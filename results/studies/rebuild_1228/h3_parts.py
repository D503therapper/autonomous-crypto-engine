"""H3 - HOCKEY: every part of the dog score on eight seasons (five of them never replayed). Direction z = on the dogs
a part LIFTS do they win more than the close says, on the dogs it CUTS fewer; and what a point of each part is WORTH
(slope of won - close on the part's points) - is the hand-set weight the right size?"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hlib import *

R = load("nhl")
dogs = [r for r in R if 100 <= r["odds"] <= 350 and r.get("dog_score") is not None and r.get("parts")]
keys = defaultdict(int)
for r in dogs:
    for k, v in r["parts"].items():
        if k != "_uncapped":
            keys[k] += 1
print(f"dogs {len(dogs)}")
print(f"{'part':28s} {'fires':>6s} {'avg pts':>8s} | worth a point: all (z)   old      mid     held+now | dir z all / old / mid / held+now")


def worth(rs, k):
    xs = [(r["parts"].get(k, 0.0) / 100, r["y"] - pm(r), pm(r)) for r in rs]
    sxx = sum(x * x for x, _, _ in xs)
    if not sxx:
        return 0.0, 0.0
    b = sum(x * e for x, e, _ in xs) / sxx
    se = math.sqrt(sum(x * x * p * (1 - p) for x, _, p in xs)) / sxx
    return b, b / se if se else 0.0


def dirz(rs, k):
    num = var = 0.0
    for r in rs:
        v = r["parts"].get(k)
        if not v:
            continue
        sg = 1 if v > 0 else -1
        num += sg * (r["y"] - pm(r))
        var += pm(r) * (1 - pm(r))
    return num / math.sqrt(var) if var else 0.0


for k, n in sorted(keys.items(), key=lambda kv: -kv[1]):
    if n < 60:
        continue
    fire = [r for r in dogs if r["parts"].get(k)]
    avg = sum(abs(r["parts"][k]) for r in fire) / len(fire)
    cols = []
    for sel in (None, ("old",), ("mid",), ("held", "now")):
        rs = [r for r in dogs if sel is None or r["era"] in sel]
        b, z = worth(rs, k)
        cols.append(f"{b:+5.2f} ({z:+4.1f})")
    dz = " / ".join(f"{dirz([r for r in dogs if sel is None or r['era'] in sel], k):+4.1f}" for sel in (None, ("old",), ("mid",), ("held", "now")))
    print(f"{k[:28]:28s} {n:6d} {avg:8.2f} | {'  '.join(cols)} | {dz}")
print("\nthe whole stack (uncapped) and the capped score, worth a point:")
for nm, f in (("uncapped", lambda r: r["parts"].get("_uncapped", r["dog_score"])), ("capped score", lambda r: r["dog_score"])):
    out = []
    for sel in (None, ("old",), ("mid",), ("held",), ("now",)):
        rs = [r for r in dogs if sel is None or r["era"] in sel]
        b, z, n = slope(rs, lambda r: f(r) / 100)
        out.append(f"{(sel or ('all',))[0]} {b:+.2f} (z{z:+.1f}, n{n})")
    print(f"  {nm:14s} " + "  ".join(out))
