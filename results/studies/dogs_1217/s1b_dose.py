"""12/17 - THE 2u DOGS - STUDY 1b: THE COLLEGE HOOPS DOG READ'S DOSE, THE TEST A SIZE STANDS ON.
The slot is 2u at a read of 5+ (11/17) and the 🔍 gap play 2u at 6+ (11/4) because "the read's dose holds": a bigger read
was said to win MORE against its price than a read of 4. Here, on today's code (R3 2023-26 + this season to 12/15):
  (a) read 5+ against read 4, each stretch: points of win chance over the no-vig close, the gap and its z
  (b) the placebo both ways - is a read-5+ play any better than a read-4 play?
  (c) a quarter of Kelly on the low end of each band's win rate (the yardstick the 💎 and the college max play were sized on)
  (d) the live record by the read the pick posted at (picks.json since 11/14)
  (e) what each size rule did on the slot and on the gap play; the worst stretch
Usage: python results/studies/dogs_1217/s1b_dose.py > results/studies/dogs_1217/s1b_dose.out"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xlib as X  # noqa: E402

R = X.load()
SLOT = X.slot(R)
S4 = [r for r in SLOT if 4 <= r["dog_read"] < 5]
S5 = [r for r in SLOT if r["dog_read"] >= 5]
CB = [r for r in R if r["league"] == "ncaab" and 100 <= r["odds"] <= 350 and r.get("dog_read") is not None and (r.get("read_parts") or {}).get("games_ok")]


def over(rs):
    n = len(rs)
    if not n:
        return None
    d = sum(r["won"] - r["nv"] for r in rs) / n
    se = math.sqrt(sum(r["nv"] * (1 - r["nv"]) for r in rs)) / n
    return n, 100 * d, 100 * se


print("(a) READ 5+ AGAINST READ 4 IN THE SLOT - points of win chance over the no-vig close")
print(f"  {'stretch':22s} {'read 4':>24s} {'read 5+':>24s} {'5+ minus 4':>16s}")
for nm, f in (("train (to 6/30/25)", lambda r: r["h"] == "train"), ("held (to 10/12/26)", lambda r: r["h"] == "held"), ("train + held", lambda r: r["h"] != "now"),
              ("NOW (this season)", lambda r: r["h"] == "now"), ("everything", lambda r: True)):
    a, b = over([r for r in S4 if f(r)]), over([r for r in S5 if f(r)])
    if a and b:
        z = (b[1] - a[1]) / math.sqrt(a[2] ** 2 + b[2] ** 2)
        print(f"  {nm:22s} {a[1]:+6.1f} pts on {a[0]:3d} (±{a[2]:4.1f}) {b[1]:+6.1f} pts on {b[0]:3d} (±{b[2]:4.1f}) {b[1] - a[1]:+7.1f} (z {z:+.2f})")
print("  ... the same on EVERY hoops dog at the read (not only the two the slot takes):")
for nm, f in (("train + held", lambda r: r["h"] != "now"), ("NOW (this season)", lambda r: r["h"] == "now"), ("everything", lambda r: True)):
    a, b = over([r for r in CB if 4 <= r["dog_read"] < 5 and f(r)]), over([r for r in CB if r["dog_read"] >= 5 and f(r)])
    z = (b[1] - a[1]) / math.sqrt(a[2] ** 2 + b[2] ** 2)
    print(f"  {nm:22s} {a[1]:+6.1f} pts on {a[0]:3d} (±{a[2]:4.1f}) {b[1]:+6.1f} pts on {b[0]:3d} (±{b[2]:4.1f}) {b[1] - a[1]:+7.1f} (z {z:+.2f})")

print("\n(b) THE PLACEBO (price-matched, 2,000 draws): is a read-5+ slot play better than a read-4 slot play?")
print("  read 5+ drawn from the read-4 plays, everything:", X.placebo(S5, S4), "of 2,000 as good")
print("  ... train + held only (before this season):", X.placebo([r for r in S5 if r["h"] != "now"], [r for r in S4 if r["h"] != "now"]), "of 2,000 as good")
print("  read 4 drawn from the read-5+ plays, everything:", X.placebo(S4, S5), "of 2,000 as good")

print("\n(c) A QUARTER OF KELLY ON THE LOW END OF THE WIN RATE (1u = 1% of the roll)")
for nm, rs in (("read 4", S4), ("read 5+", S5), ("read 4+ together", S4 + S5), ("read 5+ before this season", [r for r in S5 if r["h"] != "now"])):
    n, w = len(rs), sum(r["won"] for r in rs)
    p = w / n
    se = math.sqrt(p * (1 - p) / n)
    b = sum(r["dec"] for r in rs) / n - 1
    out = []
    for k in (0, 1, 1.5, 2):
        q = p - k * se
        out.append(f"{k:g} SE low: {max(0.0, (q * b - (1 - q)) / b) / 4 * 100:.1f}u")
    print(f"  {nm:28s} {w}-{n - w} ({100 * p:.1f}% at an average {b + 1:.2f}) -> " + " | ".join(out))

print("\n(d) LIVE - every college hoops dog slot / 🔍 gap play graded, by the read it posted at")
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
live = []
for p in json.load(open(os.path.join(REPO, "data", "sports", "picks.json"))):
    if p.get("status") not in ("won", "lost") or not p.get("legs"):
        continue
    l = p["legs"][0]
    if l.get("league") != "ncaab" or l.get("market", "ml") != "ml" or not ((p.get("ncaab_play") or {}).get("slot") == "dog" or p.get("gap") is not None):
        continue
    rd = (p.get("ncaab_play") or {}).get("dog_read")
    rd = l.get("dog_read") if rd is None else rd
    if rd is None:
        continue
    live.append(dict(read=rd, won=p["status"] == "won", u=float(p.get("units") or 0), dec=float(p["dec"]), date=p["date"], team=l["team"], nv=l.get("p_market") or 1 / float(p["dec"])))
for nm, lo, hi in (("read 3 (the road dog, ½u)", 0, 4), ("read 4 (1u)", 4, 5), ("read 5+ (2u)", 5, 99), ("  read 5", 5, 6), ("  read 6", 6, 7), ("  read 7+", 7, 99)):
    rs = [r for r in live if lo <= r["read"] < hi]
    w = sum(r["won"] for r in rs)
    net = sum(r["u"] * (r["dec"] - 1) if r["won"] else -r["u"] for r in rs)
    ex = sum(r["nv"] for r in rs)
    print(f"  {nm:28s} {w}-{len(rs) - w}  {net:+5.1f}u on {sum(r['u'] for r in rs):4.1f}u | the prices expected {ex:.1f} wins")
a = [r for r in live if r["read"] < 5]
b = [r for r in live if r["read"] >= 5]
wa, wb = sum(r["won"] for r in a), sum(r["won"] for r in b)


def hyper(k, K, n, N):
    return math.comb(K, k) * math.comb(N - K, n - k) / math.comb(N, n)


N, K, n = len(a) + len(b), wa + wb, len(b)
pv = sum(hyper(k, K, n, N) for k in range(0, wb + 1))
print(f"  read under 5: {wa}-{len(a) - wa} | read 5+: {wb}-{len(b) - wb} | if the two were the same bet, 5+ this far behind or worse: {100 * pv:.1f}% (Fisher, one side)")
exb = sum(r["nv"] for r in b)
print(f"  the read-5+ plays' own prices expected {exb:.1f} wins of {len(b)}; a read of 5+ says about {exb + 0.055 * len(b):.1f}")

print("\n(e) THE SIZE RULES ON THE SLOT (replay, flat at the close) - units, ROI, the worst stretch")
YRS = 3.2
for nm, f in (("today: ½u road-3 / 1u at 4 / 2u at 5+", lambda r: r["su"]), ("1u at 4+, no 2u (WIRED from 12/18)", lambda r: 0.5 if r["dog_read"] < 4 else 1.0),
              ("2u at 6+ only (the 11/4 ladder)", lambda r: 0.5 if r["dog_read"] < 4 else 2.0 if r["dog_read"] >= 6 else 1.0),
              ("2u at 7+ only", lambda r: 0.5 if r["dog_read"] < 4 else 2.0 if r["dog_read"] >= 7 else 1.0),
              ("2u at every read of 4+ (the owner's option)", lambda r: 0.5 if r["dog_read"] < 4 else 2.0)):
    row = []
    for k in ("all", "train", "held", "now"):
        rs = [r for r in SLOT if k == "all" or r["h"] == k]
        net, risk = sum(f(r) * X.flat(r) for r in rs), sum(f(r) for r in rs)
        row.append(f"{k} {net:+6.1f}u on {risk:5.1f}u ({100 * net / risk:+5.1f}%)")
    tot = sum(f(r) * X.flat(r) for r in SLOT)
    print(f"  {nm:44s} " + " | ".join(row) + f" | {tot / YRS:+5.1f}u a year | worst stretch {X.worst([(r, f(r)) for r in SLOT]):+5.1f}u")
GAP = [r for r in R if r["kind"] == "gap" and r["league"] == "ncaab"]
print("  the 🔍 hoops gap play as the replay posted it:")
for nm, f in (("today: 1u, 2u at a read of 6+", lambda r: 2.0 if (r.get("dog_read") or 0) >= 6 else 1.0), ("1u flat (WIRED from 12/18)", lambda r: 1.0)):
    row = []
    for k in ("all", "train", "held", "now"):
        rs = [r for r in GAP if k == "all" or r["h"] == k]
        net, risk = sum(f(r) * X.flat(r) for r in rs), sum(f(r) for r in rs)
        row.append(f"{k} {sum(r['won'] for r in rs)}-{sum(not r['won'] for r in rs)} {net:+6.1f}u on {risk:5.1f}u")
    print(f"  {nm:44s} " + " | ".join(row) + f" | worst stretch {X.worst([(r, f(r)) for r in GAP]):+5.1f}u")
