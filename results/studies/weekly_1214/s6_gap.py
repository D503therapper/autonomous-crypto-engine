"""12/14 - THE WEEKLY SIZING + EDGES REVIEW - S6: THE 🔍 COLLEGE HOOPS GAP PLAY (0-2 live, -3u) - read only.
The board rig holds 31 gap plays (the slot takes the best two reads first), too few to say anything. The rig's ROWS hold
EVERY college hoops moneyline candidate of 2023-10 -> 2026-11-29 on today's code, with the efficiency read (x.eff_p),
the no-vig price, the dog read, the study fades (dog_spots) and the games played - so the gap play's own rule
(sports.gap_plays: a dog +100..+350, the efficiency read over 50% and 15+ points over the no-vig price, dog_spots 0+,
both teams 4+ games, never a trap) is rebuilt here on EVERY dog it fires on, slot or not - at the CLOSE and at ESPN's
OPEN (the board bets the morning) - and cut the way its size is cut (the dog read under 4 / 4-5 / 6+ = 1u / 1u / 2u).
Train = to 2025-06-30, held = after (tlib's halves). The 11/4 study built it on 2018-25 (102-103 +22.6% on 205).
Usage: python results/studies/weekly_1214/s6_gap.py > results/studies/weekly_1214/s6_gap.out"""
import glob
import json
import math
import os
import random
from collections import defaultdict

ROWS = []
ALLDOG = []
for f in sorted(glob.glob(os.path.expanduser("~/.cache/d503_dogs1117/rows/f*.jsonl"))):
    for ln in open(f):
        r = json.loads(ln)
        if r["league"] != "ncaab" or r["market"] != "ml" or not 100 <= r["odds"] <= 350 or r.get("result") not in ("won", "lost"):
            continue
        if r.get("p_market") is None or not r.get("dec"):
            continue
        ALLDOG.append(r)
        x = r.get("x") or {}
        ep = x.get("eff_p")
        if r.get("trap") or ep is None or ep <= 0.5:
            continue
        if round(r.get("dog_spots") or 0, 2) < 0:
            continue
        if min(r.get("games_in") or 0, r.get("opp_games_in") or 0) < 4:
            continue
        r["gap"] = ep - r["p_market"]
        if r["gap"] >= 0.15 - 1e-9:
            ROWS.append(r)
seen = set()
ROWS = [r for r in ROWS if not ((r["gid"], r["side"]) in seen or seen.add((r["gid"], r["side"])))]
seen = set()
ALLDOG = [r for r in ALLDOG if not ((r["gid"], r["side"]) in seen or seen.add((r["gid"], r["side"])))]


def dec(o):
    return 1 + (o / 100 if o > 0 else 100 / -o)


def flat(r, opn=False):
    if opn:
        o = r.get("ml_home_open") if r["side"] == "home" else r.get("ml_away_open")
        try:
            o = float(o)
        except (TypeError, ValueError):
            return None
        if not 100 <= o <= 400:
            return None
        return dec(o) - 1 if r["result"] == "won" else -1.0
    return r["dec"] - 1 if r["result"] == "won" else -1.0


def half(d):
    return "train" if d <= "2025-06-30" else "held"


def season(d):
    return int(d[:4]) + (1 if d[5:7] >= "07" else 0)


def s(rs, opn=False):
    v = [(r, flat(r, opn)) for r in rs]
    v = [(r, x) for r, x in v if x is not None]
    if not v:
        return "   -            "
    w = sum(1 for _, x in v if x > 0)
    return f"{w:3d}-{len(v) - w:<3d} {100 * sum(x for _, x in v) / len(v):+6.1f}%"


def line(nm, rs):
    if not rs:
        print(f"  {nm:52s}   0")
        return
    exp = sum(r["p_market"] for r in rs)
    var = sum(r["p_market"] * (1 - r["p_market"]) for r in rs)
    w = sum(r["result"] == "won" for r in rs)
    seas = defaultdict(float)
    for r in rs:
        seas[season(r["date"])] += flat(r)
    print(f"  {nm:52s} {s(rs)} | the close expects {exp:5.1f}, z {(w - exp) / math.sqrt(var):+.2f} | train {s([r for r in rs if half(r['date']) == 'train'])}"
          f" | HELD {s([r for r in rs if half(r['date']) == 'held'])} | up {sum(v > 0 for v in seas.values())}/{len(seas)} ("
          + " ".join(f"{k % 100}:{v:+.0f}/{sum(1 for r in rs if season(r['date']) == k)}" for k, v in sorted(seas.items())) + f") | at the OPEN {s(rs, True)}")


def placebo(rs, pool, draws=2000, seed=1214):
    """a price-matched random draw: the same count from the pool's dogs in the same +50 price band"""
    bands = defaultdict(list)
    for r in pool:
        bands[min(r["odds"] // 50, 6)].append(flat(r))
    need = defaultdict(int)
    for r in rs:
        need[min(r["odds"] // 50, 6)] += 1
    mine = sum(flat(r) for r in rs)
    rnd = random.Random(seed)
    hit = 0
    for _ in range(draws):
        t = 0.0
        for b, n in need.items():
            t += sum(rnd.sample(bands[b], n))
        hit += t >= mine - 1e-9
    return hit


print(f"==== THE 🔍 COLLEGE HOOPS GAP PLAY'S RULE ON EVERY DOG IT FIRES ON (the rig's rows, 2023-10 -> 2026-11-29): {len(ROWS)} dogs; every college hoops dog +100..+350 with a price: {len(ALLDOG)}")
line("every college hoops dog +100..+350 (the base)", ALLDOG)
line("the gap play's rule (15+ over, backed, no fade, 4+)", ROWS)
print(f"     a price-matched random draw of college hoops dogs as good: {placebo(ROWS, ALLDOG)} of 2,000")
print(" -- by the dog read (the size: 1u under 6, 2u at 6+)")
line("   the dog read under 4 (1u - the slot would not take it)", [r for r in ROWS if (r.get("dog_read") or 0) < 4])
line("   the dog read 4-5 (1u - the slot's own dogs)", [r for r in ROWS if 4 <= (r.get("dog_read") or 0) < 6])
line("   the dog read 6+ (2u)", [r for r in ROWS if (r.get("dog_read") or 0) >= 6])
x = [r for r in ROWS if (r.get("dog_read") or 0) < 4]
if len(x) > 5:
    print(f"     the read-under-4 gap dogs against a price-matched random draw: as good {placebo(x, ALLDOG)} of 2,000")
x = [r for r in ROWS if (r.get("dog_read") or 0) >= 6]
if len(x) > 5:
    print(f"     the read-6+ gap dogs against a price-matched random draw: as good {placebo(x, ALLDOG)} of 2,000; against the other gap dogs: {placebo(x, ROWS) if len(ROWS) > 2 * len(x) else '-'}")
print(" -- by what the board made of it on the rig")
for kk in ("gap", "ncaabplay", "floor", None):
    line(f"   kind on the rig's board: {kk}", [r for r in ROWS if r.get("kind") == kk])
print(" -- by the gap")
line("   the gap 15-20", [r for r in ROWS if r["gap"] < 0.20])
line("   the gap 20-30", [r for r in ROWS if 0.20 <= r["gap"] < 0.30])
line("   the gap 30+", [r for r in ROWS if r["gap"] >= 0.30])
print(" -- by the floor and the price")
line("   home dog (true home floor)", [r for r in ROWS if r.get("home") and not r.get("neutral")])
line("   road dog", [r for r in ROWS if not r.get("home") and not r.get("neutral")])
line("   neutral site", [r for r in ROWS if r.get("neutral")])
line("   +100..+150", [r for r in ROWS if r["odds"] <= 150])
line("   +151..+350", [r for r in ROWS if r["odds"] > 150])
print(" -- the control: the same dogs with the gap 10-15")
C = []
seen = set()
for f in sorted(glob.glob(os.path.expanduser("~/.cache/d503_dogs1117/rows/f*.jsonl"))):
    for ln in open(f):
        r = json.loads(ln)
        if r["league"] != "ncaab" or r["market"] != "ml" or not 100 <= r["odds"] <= 350 or r.get("result") not in ("won", "lost") or r.get("p_market") is None:
            continue
        ep = (r.get("x") or {}).get("eff_p")
        if r.get("trap") or ep is None or ep <= 0.5 or round(r.get("dog_spots") or 0, 2) < 0 or min(r.get("games_in") or 0, r.get("opp_games_in") or 0) < 4:
            continue
        if 0.10 <= ep - r["p_market"] < 0.15 - 1e-9 and (r["gid"], r["side"]) not in seen:
            seen.add((r["gid"], r["side"]))
            C.append(r)
line("   the gap 10-15 (never a play)", C)

print("\n==== THE SIZE: what each rule would have made on these dogs (units, the close)")


def money(nm, u):
    t = {"train": [0.0, 0.0], "held": [0.0, 0.0]}
    per = defaultdict(float)
    for r in ROWS:
        z = u(r)
        if not z:
            continue
        t[half(r["date"])][0] += z * flat(r)
        t[half(r["date"])][1] += z
        per[r["date"]] += z * flat(r)
    run = peak = dd = 0.0
    for d in sorted(per):
        run += per[d]
        peak = max(peak, run)
        dd = min(dd, run - peak)
    net, risk = t["train"][0] + t["held"][0], t["train"][1] + t["held"][1]
    print(f"  {nm:52s} {net:+6.1f}u on {risk:5.1f}u ({100 * net / risk if risk else 0:+5.1f}%) | train {t['train'][0]:+6.1f}u | held {t['held'][0]:+6.1f}u | worst stretch {dd:+5.1f}u")


money("today: 1u, 2u at a dog read of 6+", lambda r: 2.0 if (r.get("dog_read") or 0) >= 6 else 1.0)
money("1u flat", lambda r: 1.0)
money("½u flat", lambda r: 0.5)
money("only at a dog read of 4+ (1u / 2u)", lambda r: 0 if (r.get("dog_read") or 0) < 4 else 2.0 if (r.get("dog_read") or 0) >= 6 else 1.0)
money("½u under a read of 4, 1u at 4-5, 2u at 6+", lambda r: 0.5 if (r.get("dog_read") or 0) < 4 else 2.0 if (r.get("dog_read") or 0) >= 6 else 1.0)
