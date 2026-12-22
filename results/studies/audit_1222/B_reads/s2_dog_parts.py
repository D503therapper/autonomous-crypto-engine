"""S2a - EVERY PART OF THE DOG SCORE (hockey / NBA / NFL / college football), on the replay board's dog rows +100..+350.
A row carries what each fact was worth in its score (funnel6.parts: the score with the fact taken off, the cap lifted).
For each part:  fires, its average points, and THE DIRECTION TEST - on the dogs it LIFTS do they win more than the close
says, on the dogs it CUTS fewer?  dir z = sum(sign(points) x (won - close)) / sd.  By half (train = the seasons the weights
were fit on, held = 2025-26, NOW = this season, the only games nothing was fit on).
Then THE GATE TEST for each part: the dogs the part pushed OVER the Dog gate (score >= gate, score without it < gate)
and the dogs it pushed UNDER (score < gate, without it >= gate) - the picks the weight changes. A weight is sharp when
the ones it lets in win and the ones it keeps out lose.
Then the cap: how often STUDY_CAP binds and what the capped dogs do."""
import math
from collections import defaultdict
import alib as A

R = [r for r in A.load() if r.get("parts") and r.get("dog_score") is not None and 100 <= r["odds"] <= 350 and r.get("p_market")]
GATE = {"nhl": 6.0, "nba": 4.0, "nfl": 8.0, "ncaaf": 4.0}
CAP = 6.0
cells = 0


def dz(rs, key):
    v = sum((1 if r["parts"][key] > 0 else -1) * (r["y"] - r["p_market"]) for r in rs)
    sd = math.sqrt(sum(r["p_market"] * (1 - r["p_market"]) for r in rs))
    return v, (v / sd if sd else 0.0)


def without(r, key):
    un = r["parts"]["_uncapped"]
    sp = un - r["dog_base"] - r["parts"][key]
    return r["dog_base"] + max(-CAP, min(CAP, sp))


for lg in ("nhl", "nba", "nfl", "ncaaf"):
    rs = [r for r in R if r["league"] == lg]
    base = A.st(rs)
    print(f"\n==================== {lg}: {len(rs)} dogs +100..+350, every dog {A.s(base)}")
    for h in ("train", "held", "now"):
        print(f"     {h:5s} every dog {A.s(A.st([r for r in rs if r['half'] == h]))}")
    keys = defaultdict(int)
    for r in rs:
        for k in r["parts"]:
            if k != "_uncapped":
                keys[k] += 1
    print(f"\n  {'part':22s} {'fires':>5s} {'avg':>5s} | {'LIFTED (+)':34s} | {'CUT (-)':34s} | dir z: all / train / held / NOW | verdict")
    out = []
    for k, n in sorted(keys.items(), key=lambda x: -x[1]):
        fs = [r for r in rs if k in r["parts"]]
        if len(fs) < 25:
            continue
        cells += 1
        up, dn = [r for r in fs if r["parts"][k] > 0], [r for r in fs if r["parts"][k] < 0]
        z = {h: dz([r for r in fs if h == "all" or r["half"] == h], k)[1] for h in ("all", "train", "held", "now")}
        nn = {h: len([r for r in fs if r["half"] == h]) for h in ("train", "held", "now")}
        oos = dz([r for r in fs if r["half"] != "train"], k)[1]
        v = "SHARP" if z["all"] >= 2 and oos > 0.5 else "ok" if z["all"] >= 1 and oos > 0 else "WRONG WAY" if z["all"] <= -1 or oos <= -1.5 else "noise"
        out.append((k, v, z, oos, len(fs)))
        print(f"  {k:22s} {len(fs):5d} {sum(r['parts'][k] for r in fs) / len(fs):+5.1f} | {A.s(A.st(up))} | {A.s(A.st(dn))} | {z['all']:+5.2f} / {z['train']:+5.2f} / {z['held']:+5.2f} ({nn['held']}) / {z['now']:+5.2f} ({nn['now']}) | {v}")
    print(f"\n  -- THE GATE TEST ({lg} gate {GATE[lg]}): the dogs a part moved across the gate (dog_own_ok not asked - the score alone)")
    for k, v, z, oos, n in out:
        fs = [r for r in rs if k in r["parts"]]
        let_in = [r for r in fs if r["dog_score"] >= GATE[lg] > without(r, k)]
        kept_out = [r for r in fs if r["dog_score"] < GATE[lg] <= without(r, k)]
        if len(let_in) + len(kept_out) < 15:
            continue
        cells += 2
        print(f"  {k:22s} LET IN {A.s(A.st(let_in))} | KEPT OUT {A.s(A.st(kept_out))}")
    # the cap
    capped_up = [r for r in rs if r["parts"]["_uncapped"] - r["dog_base"] > CAP + 1e-9]
    capped_dn = [r for r in rs if r["parts"]["_uncapped"] - r["dog_base"] < -CAP - 1e-9]
    print(f"\n  -- STUDY_CAP (±6): binds UP on {len(capped_up)} ({100 * len(capped_up) / len(rs):.0f}%), DOWN on {len(capped_dn)} ({100 * len(capped_dn) / len(rs):.0f}%)")
    A.line("capped UP (the stack > +6)", capped_up)
    A.line("capped DOWN (the stack < -6)", capped_dn)
    for lo, hi in ((-99, -9), (-9, -6), (-6, -3), (-3, -1), (-1, 1), (1, 3), (3, 6), (6, 9), (9, 99)):
        sub = [r for r in rs if lo <= r["parts"]["_uncapped"] - r["dog_base"] < hi]
        cells += 1
        A.line(f"uncapped study points {lo:+d}..{hi:+d}", sub)
    print("  -- how many parts fire on a dog, and does MORE agreement mean more?")
    for nlo, nhi in ((0, 0), (1, 1), (2, 2), (3, 3), (4, 5), (6, 99)):
        for sg, f in (("for", lambda r: sum(1 for k, x in r["parts"].items() if k != "_uncapped" and x > 0)),
                      ("against", lambda r: sum(1 for k, x in r["parts"].items() if k != "_uncapped" and x < 0))):
            sub = [r for r in rs if nlo <= f(r) <= nhi]
            if len(sub) >= 40:
                cells += 1
                A.line(f"{nlo}-{nhi} parts {sg}", sub)
print(f"\ncells read: {cells}")
