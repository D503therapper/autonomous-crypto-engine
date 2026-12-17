"""12/17 - THE 2u DOGS - STUDY 16b: THE HOCKEY DOG OF THE DAY WHEN ITS TWO READS DISAGREE ABOUT THE PRICE (one of the
weighed read / the own read over the real price, the other under) - the 12/14 review's two watch cells put together,
with the new rows and the live picks. A cut made of two cells already seen on these rows: a LEAD's test, not a rule's.
Usage: python results/studies/dogs_1217/s16b_disagree.py > results/studies/dogs_1217/s16b_disagree.out"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xlib as X  # noqa: E402

R = X.load()
H2U = [r for r in R if r["league"] == "nhl" and 100 <= r["odds"] <= 150 and r["kind"] in ("dog", "dogplay")]
wo = lambda r: (r["p"] or 0) * r["dec"] > 1          # noqa: E731
oo = lambda r: (r["raw_own"] or 0) * r["dec"] > 1    # noqa: E731
dis = lambda r: wo(r) != oo(r)                        # noqa: E731
for nm, pool in (("the Dog of the Day", [r for r in H2U if r["kind"] == "dog"]), ("the runner-up", [r for r in H2U if r["kind"] == "dogplay"]), ("both", H2U)):
    a, b = [r for r in pool if dis(r)], [r for r in pool if not dis(r)]
    X.cell(f"{nm}: the reads DISAGREE", a)
    X.cell(f"{nm}: the reads agree", b)
    print(f"      disagree drawn from agree (price-matched): {X.placebo(a, b, lo=True)} of 2,000 as bad")
D = [r for r in H2U if r["kind"] == "dog"]
for nm, f in (("2u everywhere (today)", lambda r: 2.0), ("1u when the reads disagree", lambda r: 1.0 if dis(r) else 2.0), ("½u when the reads disagree", lambda r: 0.5 if dis(r) else 2.0)):
    row = []
    for k in ("all", "train", "held", "now"):
        rs = [r for r in D if k == "all" or r["h"] == k]
        net, risk = sum(f(r) * X.flat(r) for r in rs), sum(f(r) for r in rs)
        row.append(f"{k} {net:+6.1f}u on {risk:5.1f}u")
    print(f"  the hockey Dog, {nm:28s} " + " | ".join(row) + f" | worst stretch {X.worst([(r, f(r)) for r in D]):+5.1f}u")
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
print("LIVE - the hockey Dog of the Day / runner-up at +100..+150 since 10/25, by whether the reads on the leg disagree:")
for p in json.load(open(os.path.join(REPO, "data", "sports", "picks.json"))):
    if p.get("status") not in ("won", "lost") or not p.get("legs") or p["date"] < "2026-10-25":
        continue
    l = p["legs"][0]
    if l.get("league") != "nhl" or not 100 <= (l.get("odds") or 0) <= 150 or not (p.get("kind") == "dog" or p.get("dog_play")):
        continue
    if l.get("p") is None or l.get("raw_own") is None:
        continue
    d = (l["p"] * p["dec"] > 1) != (l["raw_own"] * p["dec"] > 1)
    print(f"   {p['date']} {l['team']:14s} {l['odds']:+4.0f} {p.get('units')}u {'DISAGREE' if d else 'agree   '} weighed {100 * l['p']:.1f} own {100 * l['raw_own']:.1f} needs {100 / p['dec']:.1f}  {p['status']}  {'Dog' if p.get('kind') == 'dog' else 'runner-up'}")

print("\nROBUSTNESS - if 'the reads disagree' is a real thing it should show past the one cell it was found in:")
wo, oo = (lambda r: (r["p"] or 0) * r["dec"] > 1), (lambda r: (r["raw_own"] or 0) * r["dec"] > 1)
NH = [r for r in R if r["league"] == "nhl" and 100 <= r["odds"] <= 350]
for nm, pool in (("every hockey dog +100..+150, score 6+", [r for r in NH if r["odds"] <= 150 and r["dog_score"] >= 6]),
                 ("every hockey dog +100..+150, score 0..6", [r for r in NH if r["odds"] <= 150 and 0 <= r["dog_score"] < 6]),
                 ("every hockey dog +100..+150", [r for r in NH if r["odds"] <= 150]),
                 ("the hockey Dog / runner-up past +150", [r for r in NH if r["odds"] > 150 and r["kind"] in ("dog", "dogplay")]),
                 ("the hockey floor", [r for r in NH if r["kind"] == "floor"]),
                 ("every POSTED NBA dog", [r for r in R if r["league"] == "nba" and r["odds"] >= 100 and r["kind"]]),
                 ("every POSTED football dog", [r for r in R if r["league"] in ("nfl", "ncaaf") and r["odds"] >= 100 and r["kind"]])):
    X.cell(f"{nm}: DISAGREE", [r for r in pool if wo(r) != oo(r)], w=56)
    X.cell(f"{nm}: agree", [r for r in pool if wo(r) == oo(r)], w=56)
print("  ... the Dog's two disagreeing cells apart, and the same cells against the NO-VIG price instead of the real one:")
D = [r for r in H2U if r["kind"] == "dog"]
X.cell("the Dog: weighed UNDER / own OVER the price", [r for r in D if not wo(r) and oo(r)], w=56)
X.cell("the Dog: weighed OVER / own UNDER the price", [r for r in D if wo(r) and not oo(r)], w=56)
wn, on = (lambda r: (r["p"] or 0) > r["nv"]), (lambda r: (r["raw_own"] or 0) > r["nv"])
X.cell("the Dog: the reads disagree about the NO-VIG price", [r for r in D if wn(r) != on(r)], w=56)
X.cell("the Dog: they agree about the no-vig price", [r for r in D if wn(r) == on(r)], w=56)
print("  ... by how far apart the two reads are (points), the Dog:")
for lo, hi in ((0, 1), (1, 2.5), (2.5, 5), (5, 99)):
    X.cell(f"the Dog: the reads {lo}-{hi} points apart", [r for r in D if lo <= 100 * abs((r['p'] or 0) - (r['raw_own'] or 0)) < hi], w=56)
