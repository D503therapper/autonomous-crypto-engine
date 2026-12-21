"""12/21 - THE WEEKLY SIZING + EDGES REVIEW - S6: THE HOCKEY DOG THROUGH THE FALLBACK AT ½u, NOT 2u (question 2).
12/18 daily S1 split the hockey Dog of the Day by the path it took (daily_1218/s1_nhl_dog_path.py - NOT re-run): the
gated Dog / runner-up at +100..+150 138-117 +18.7% in every stretch; the fallback's POOL (score 3..6, the own read 2+
over the no-vig market) 52-63 +0.2%, train -5.1%; the posted fallback Dogs 4-7. What this adds - the board's money:
  a  the posted fallback Dogs on the board rig (the 11/30 rows, today's sizes): each one, the ⭐ on it or not
  b  the board at: today (2u, the ⭐ on it when it is the biggest) | the fallback ½u, no ⭐ raise | the fallback 1u
  c  the standing bar on the SIZE: does the 2u cell win more than a ½u dog beside it in both halves? (the pool against
     the hockey floor dogs and against the gated Dogs - the 12/18 placebo, re-stated on the 12/17 rows)
python results/studies/weekly_1221/s6_fallback.py > results/studies/weekly_1221/s6_fallback.out"""
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "dogs_1217"))
import tlib as T  # noqa: E402
import xlib as X  # noqa: E402


def fb(r):
    return r["league"] == "nhl" and r["kind"] == "dog" and r["odds"] <= 150 and not r.get("dog_gate") and not r["max"]


print("==== a. THE POSTED FALLBACK HOCKEY DOGS AT +100..+150 ON THE BOARD RIG (2023-10 -> 2026-11-29)")
rows = [r for r in T.P if fb(r)]
for r in sorted(rows, key=lambda r: r["date"]):
    print(f"  {r['date']} {r['team'][:16]:16s} {r['odds']:+5d} score {r.get('dog_score')} {r['result']:5s} own size {r['u0']:g}u, carries {r['u']:g}u{' ⭐' if r['star'] else ''} [{T.half(r['date'])}]")
T.line("the posted fallback Dogs", rows)
T.line("the gated hockey Dogs at +100..+150", [r for r in T.P if r["league"] == "nhl" and r["kind"] == "dog" and r["odds"] <= 150 and r.get("dog_gate") and not r["max"]])
T.line("the gated short runner-up", [r for r in T.P if r["league"] == "nhl" and r["kind"] == "dogplay" and r["odds"] <= 150])
T.line("hockey floor dogs (½u)", [r for r in T.P if r["league"] == "nhl" and r["kind"] == "floor"])

print("\n==== b. THE BOARD'S MONEY")
base = T.board(lambda r: r["u"])
print(T.brow("today's sizes (the fallback Dog 2u)", base))
print(T.brow("the fallback Dog ½u, the ⭐ never raises it", T.board(lambda r: 0.5 if fb(r) else r["u"]), base))
print(T.brow("the fallback Dog 1u", T.board(lambda r: 1.0 if fb(r) else r["u"]), base))
print("  (the ⭐ is not re-dealt here: on a day the fallback Dog was the board's biggest play it keeps the label at ½u)")

print("\n==== c. THE KIND ON THE 12/17 ROWS (2023-10 -> 12/15/2026) - is the 2u earned?")
R = [r for r in X.load() if r["league"] == "nhl" and r["market"] == "ml" and 100 <= r["odds"] <= 150]
pool = [r for r in R if not r.get("dog_gate") and 3 <= (r.get("dog_score") or -99) < 6 and r.get("raw_own") is not None and r["raw_own"] - r["nv"] >= 0.02]
gated = [r for r in R if r.get("dog_gate") and r.get("kind") in ("dog", "dogplay")]
X.cell("the fallback's pool", pool)
X.cell("the gated Dog / runner-up, posted", gated)
X.cell("every hockey dog +100..+150", R)
rnd = random.Random(1221)
a = X.st(pool)["over"]
lo = sum(1 for _ in range(2000) if X.st(rnd.sample(gated, len(pool)))["over"] <= a)
hi = sum(1 for _ in range(2000) if X.st(rnd.sample(R, len(pool)))["over"] >= a)
print(f"  a random {len(pool)} of the gated Dogs runs as low as the pool {lo} of 2,000; a random {len(pool)} of EVERY hockey dog +100..+150 as high {hi} of 2,000")
for nm, f in (("score 3..4", lambda r: r["dog_score"] < 4), ("score 4..5", lambda r: 4 <= r["dog_score"] < 5), ("score 5..6", lambda r: r["dog_score"] >= 5)):
    X.cell("  the pool, " + nm, [r for r in pool if f(r)])
