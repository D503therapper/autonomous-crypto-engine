"""THE 2020-21 STUDY, PART 2 - the hard look at the two cells that came out of study_2021.py alive
("the model likes a FAVORITE more than its price does" and "the model's value sides in the Win Cup"), and WHEN the
price was read.

    python3 study_2021b.py <tt_2021.csv.gz>

1. when the price was read: the row's first-saved stamp against the start time
2. the favorite cell: dose, leagues, weeks, other rating speeds (is it the model or one lucky setting?), the price
   band, a point / two points worse, the plain favorite-longshot control (is it just "bet short favorites"?)
3. the Win Cup cell the same way
Counted cells are printed at the end."""
import csv
import gzip
import math
import sys
from collections import defaultdict
from datetime import datetime

import numpy as np

import tt_lib as L

PATH = sys.argv[1]
ms = L.load(PATH)
seen = {}
with gzip.open(PATH, "rt", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        if r.get("seen"):
            seen[r["id"]] = datetime.strptime(r["seen"], "%Y-%m-%d %H:%M:%S")
FIRST_PRICED = min(m["t"] for m in ms if m["o1"])
FIT_FROM = datetime(2021, 1, 5)
pr = [m for m in ms if m["o1"] and m["o2"] and m["o1"] > 1 and m["o2"] > 1]
MID = sorted(m["t"] for m in pr)[len(pr) // 2]

print("1. WHEN WAS THE PRICE READ")
lead = [(m["t"] - seen[m["id"]]).total_seconds() / 3600 for m in pr if m["timed"] and m["id"] in seen]
lead = np.array(lead)
print("   priced + timed + stamped rows: %d of %d priced" % (len(lead), len(pr)))
print("   hours from first-saved to the start: 10th %.1f  25th %.1f  median %.1f  75th %.1f  90th %.1f ; saved AFTER the start: %.1f%%"
      % (*np.percentile(lead, [10, 25, 50, 75, 90]), 100 * np.mean(lead < 0)))
hrs = defaultdict(int)
for m in pr:
    if m["id"] in seen:
        hrs[seen[m["id"]].hour] += 1
print("   hour of day the priced rows were first saved:", dict(sorted(hrs.items())))

sides = []
for m in pr:
    q1, q2, _ = L.novig(m["o1"], m["o2"])
    w = 1 if m["s1"] > m["s2"] else 0
    sides.append({"o": m["o1"], "q": q1, "w": w, "t": m["t"], "m": m, "side": 1})
    sides.append({"o": m["o2"], "q": q2, "w": 1 - w, "t": m["t"], "m": m, "side": 2})
CELLS = []


def C(name, bets):
    r = L.cell(name, bets, pool=sides, split=MID)
    if r:
        CELLS.append(r)
    return r


def X_of(f):
    return [1.0, f["dm"] / 400, f["ds"] / 400, f["dp"] / 400, f["form"], f["h2h"]]


def sig(x):
    return 1 / (1 + math.exp(-x))


def run(km, ks, kp, min_n=20):
    Xf, yf, rows = [], [], []
    for m, fp, fl in L.walk(ms, km=km, ks=ks, kp=kp):
        if m["t"] < FIRST_PRICED:
            if m["t"] >= FIT_FROM and fp["na"] >= 10 and fp["nb"] >= 10:
                Xf.append(X_of(fp))
                yf.append(1.0 if m["s1"] > m["s2"] else 0.0)
        elif m["o1"] and m["o2"] and m["o1"] > 1 and m["o2"] > 1 and fp["na"] >= min_n and fp["nb"] >= min_n:
            rows.append((m, fp))
    W = L.fit_logistic(np.array(Xf), np.array(yf))
    out = []
    for m, fp in rows:
        p = sig(float(np.dot(W, X_of(fp))))
        q1, q2, _ = L.novig(m["o1"], m["o2"])
        w = 1 if m["s1"] > m["s2"] else 0
        out.append({"o": m["o1"], "q": q1, "w": w, "t": m["t"], "m": m, "side": 1, "p": p})
        out.append({"o": m["o2"], "q": q2, "w": 1 - w, "t": m["t"], "m": m, "side": 2, "p": 1 - p})
    return out


base = run(48.0, 10.0, 60.0)
val = lambda b: b["p"] * b["o"] - 1          # noqa: E731

print("\n2. THE FAVORITE THE MODEL LIKES MORE THAN ITS PRICE DOES")
print("-- dose")
for t in (0.0, 0.03, 0.05, 0.08, 0.12):
    C("favorite, model value > %+.0f%%" % (100 * t), [b for b in base if b["q"] > 0.5 and val(b) > t])
print("-- the control: favorites the model does NOT like (value < 0) and plain short favorites")
C("favorite, model value < 0", [b for b in base if b["q"] > 0.5 and val(b) < 0])
C("favorite, model value < -10%", [b for b in base if b["q"] > 0.5 and val(b) < -0.10])
C("every favorite at 1.55 or shorter (no model)", [b for b in sides if b["o"] <= 1.55])
print("-- by the favorite's price")
for lo, hi in ((1.0, 1.4), (1.4, 1.6), (1.6, 1.75), (1.75, 2.0)):
    C("favorite %.2f-%.2f, model value > 5%%" % (lo, hi), [b for b in base if b["q"] > 0.5 and val(b) > 0.05 and lo <= b["o"] < hi])
print("-- by league")
for lg in sorted({m["league"] for m in pr}):
    C("favorite, model value > 5% - " + lg, [b for b in base if b["q"] > 0.5 and val(b) > 0.05 and b["m"]["league"] == lg])
print("-- other rating speeds (the same rule on a different model - is it one lucky setting?)")
for km, ks, kp in ((16.0, 6.0, 40.0), (24.0, 10.0, 60.0), (32.0, 14.0, 80.0), (48.0, 20.0, 120.0)):
    alt = run(km, ks, kp)
    C("favorite, value > 5%% [K %d/%d/%d]" % (km, ks, kp), [b for b in alt if b["q"] > 0.5 and b["p"] * b["o"] - 1 > 0.05])
    C("all sides, value > 5%% [K %d/%d/%d]" % (km, ks, kp), [b for b in alt if b["p"] * b["o"] - 1 > 0.05])
alt = run(48.0, 10.0, 60.0, min_n=50)
C("favorite, value > 5%, both players 50+ matches", [b for b in alt if b["q"] > 0.5 and b["p"] * b["o"] - 1 > 0.05])
print("-- by how long before the start the row was saved (timed + stamped rows)")
for lo, hi in ((-99, 1), (1, 4), (4, 9), (9, 99)):
    C("favorite, value > 5%%, saved %d-%d h before" % (lo, hi), [
        b for b in base if b["q"] > 0.5 and val(b) > 0.05 and b["m"]["timed"] and b["m"]["id"] in seen
        and lo <= (b["m"]["t"] - seen[b["m"]["id"]]).total_seconds() / 3600 < hi])
print("-- week by week (favorite, model value > 5%)")
wk = defaultdict(list)
for b in base:
    if b["q"] > 0.5 and val(b) > 0.05:
        wk[b["t"].strftime("%G-W%V")].append(b)
for k in sorted(wk):
    v = wk[k]
    print("   %s  n %3d  %3d-%-3d  exp %5.1f  ROI %+6.1f%%" % (k, len(v), sum(b["w"] for b in v), len(v) - sum(b["w"] for b in v),
                                                              sum(b["q"] for b in v), 100 * sum(b["w"] * b["o"] - 1 for b in v) / len(v)))
fav = [b for b in base if b["q"] > 0.5 and val(b) > 0.05]
for pts in (0.02, 0.03, 0.05):
    r = sum(b["w"] / (1 / b["o"] + pts) - 1 for b in fav) / len(fav)
    print("   the same bets at a price %d points of win chance worse: ROI %+.1f%%" % (100 * pts, 100 * r))
print("   mean price %.2f, the price's no-vig chance %.1f%%, the model's %.1f%%, won %.1f%%"
      % (np.mean([b["o"] for b in fav]), 100 * np.mean([b["q"] for b in fav]), 100 * np.mean([b["p"] for b in fav]),
         100 * np.mean([b["w"] for b in fav])))

print("\n3. THE WIN CUP")
wc = [b for b in base if b["m"]["league"] == "Win Cup"]
C("Win Cup: every dog (no model)", [b for b in sides if b["m"]["league"] == "Win Cup" and b["q"] < 0.5])
for t in (0.0, 0.05, 0.10):
    C("Win Cup: model value > %+.0f%%" % (100 * t), [b for b in wc if val(b) > t])
C("Win Cup: model value > 5%, favorites", [b for b in wc if val(b) > 0.05 and b["q"] > 0.5])
C("Win Cup: model value > 5%, dogs", [b for b in wc if val(b) > 0.05 and b["q"] < 0.5])
wk = defaultdict(list)
for b in wc:
    if val(b) > 0.05:
        wk[b["t"].strftime("%G-W%V")].append(b)
for k in sorted(wk):
    v = wk[k]
    print("   %s  n %3d  %3d-%-3d  exp %5.1f  ROI %+6.1f%%" % (k, len(v), sum(b["w"] for b in v), len(v) - sum(b["w"] for b in v),
                                                              sum(b["q"] for b in v), 100 * sum(b["w"] * b["o"] - 1 for b in v) / len(v)))
print("\ncells read in part 2: %d" % len(CELLS))
