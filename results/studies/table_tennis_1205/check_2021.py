"""CHECK - can the 2021 favorite cell be a leak?  (study_2021b.py: +6.3% on 372, but only about +2.9% on the 276 rows
that carry a start time and a saved stamp - the rest sits in the date-only rows.)

    python3 check_2021.py <tt_2021.csv.gz>

1. the same match saved twice under two ids (same two players, same set scores, a day apart or less) - a twin would
   hand the model the match's own result
2. heavy favorites by row kind: is any kind of row carrying an in-play price (as the 2026 file did)?
3. the favorite cell on: timed rows / date-only rows / with every twin thrown out / with the date-only rows read one
   day LATER (their results reach the ratings a day late - if the cell lives on a date slip it dies here)"""
import math
import sys
from collections import defaultdict
from datetime import datetime, timedelta

import numpy as np

import tt_lib as L

ms = L.load(sys.argv[1])
FIRST_PRICED = min(m["t"] for m in ms if m["o1"])
FIT_FROM = datetime(2021, 1, 5)

# 1. twins
by = defaultdict(list)
for m in ms:
    if m["sets"]:
        a, b = m["p1"], m["p2"]
        key = (min(a, b), max(a, b), tuple(m["sets"]) if a < b else tuple((y, x) for x, y in m["sets"]))
        by[key].append(m)
twin = set()
for k, v in by.items():
    v.sort(key=lambda m: m["t"])
    for i in range(len(v) - 1):
        if (v[i + 1]["day"] - v[i]["day"]).days <= 1:
            twin.add(v[i]["id"])
            twin.add(v[i + 1]["id"])
print("1. rows that look like the same match saved twice (same players, same set scores, within a day): %d of %d; priced among them: %d"
      % (len(twin), len(ms), sum(1 for m in ms if m["id"] in twin and m["o1"])))

pr = [m for m in ms if m["o1"] and m["o2"] and m["o1"] > 1 and m["o2"] > 1]
MID = sorted(m["t"] for m in pr)[len(pr) // 2]
print("2. favorites at 1.35 or shorter: won / the price's share")
for nm, sel in (("timed rows", lambda m: m["timed"]), ("date-only rows", lambda m: not m["timed"])):
    x = [m for m in pr if sel(m) and min(m["o1"], m["o2"]) <= 1.35]
    won = sum(1 for m in x if (m["s1"] > m["s2"]) == (m["o1"] < m["o2"]))
    e = sum(max(L.novig(m["o1"], m["o2"])[:2]) for m in x)
    print("   %-16s n %4d  won %.1f%%  price said %.1f%%" % (nm, len(x), 100 * won / len(x), 100 * e / len(x)))
sides = []
for m in pr:
    q1, q2, _ = L.novig(m["o1"], m["o2"])
    w = 1 if m["s1"] > m["s2"] else 0
    sides.append({"o": m["o1"], "q": q1, "w": w, "t": m["t"], "m": m})
    sides.append({"o": m["o2"], "q": q2, "w": 1 - w, "t": m["t"], "m": m})


def X_of(f):
    return [1.0, f["dm"] / 400, f["ds"] / 400, f["dp"] / 400, f["form"], f["h2h"]]


def run(matches):
    Xf, yf, rows = [], [], []
    for m, fp, fl in L.walk(matches, km=48.0):
        if m["t"] < FIRST_PRICED:
            if m["t"] >= FIT_FROM and fp["na"] >= 10 and fp["nb"] >= 10:
                Xf.append(X_of(fp))
                yf.append(1.0 if m["s1"] > m["s2"] else 0.0)
        elif m.get("o1") and m.get("o2") and m["o1"] > 1 and m["o2"] > 1 and fp["na"] >= 20 and fp["nb"] >= 20:
            rows.append((m, fp))
    W = L.fit_logistic(np.array(Xf), np.array(yf))
    out = []
    for m, fp in rows:
        p = 1 / (1 + math.exp(-float(np.dot(W, X_of(fp)))))
        q1, q2, _ = L.novig(m["o1"], m["o2"])
        w = 1 if m["s1"] > m["s2"] else 0
        out.append({"o": m["o1"], "q": q1, "w": w, "t": m["t"], "m": m, "p": p})
        out.append({"o": m["o2"], "q": q2, "w": 1 - w, "t": m["t"], "m": m, "p": 1 - p})
    return out


def fav(bs, thr=0.05):
    return [b for b in bs if b["q"] > 0.5 and b["p"] * b["o"] - 1 > thr]


print("3. the favorite cell (model value > 5% / > 8%)")
base = run(ms)
for thr in (0.05, 0.08):
    f = fav(base, thr)
    L.cell("as run, > %d%%" % (100 * thr), f, pool=sides, split=MID)
    L.cell("  timed rows only", [b for b in f if b["m"]["timed"]], pool=sides, split=MID)
    L.cell("  date-only rows only", [b for b in f if not b["m"]["timed"]], pool=sides, split=MID)
    L.cell("  no twin rows", [b for b in f if b["m"]["id"] not in twin], pool=sides, split=MID)
nt = run([m for m in ms if m["id"] not in twin])
for thr in (0.05, 0.08):
    L.cell("ratings rebuilt with every twin row OUT, > %d%%" % (100 * thr), fav(nt, thr), pool=sides, split=MID)
# date-only rows moved a day later for the RATINGS (their result arrives a day late); they keep their own bet day
late = []
for m in ms:
    if m["timed"]:
        late.append(m)
    else:
        c = dict(m)
        c["o1"] = c["o2"] = None           # the shifted copy only feeds the ratings
        c["t"] = m["t"] + timedelta(days=1)
        c["day"] = c["t"].date()
        late.append(c)
        if m["o1"]:
            b = dict(m)                    # the bet stays on its day; flagged so its result is not applied twice
            b["bet_only"] = True
            late.append(b)
late.sort(key=lambda m: (m["t"], m["id"]))


def walk_late(matches):
    """like run(), but bet_only rows are read and never fed to the ratings"""
    prior = L.State(km=48.0)
    pend = []
    import heapq
    seq = 0
    Xf, yf, rows = [], [], []
    for m in matches:
        while pend and pend[0][0] <= m["t"]:
            prior.update(heapq.heappop(pend)[2])
        fp = prior.feats(m)
        if m["t"] < FIRST_PRICED and not m.get("bet_only"):
            if m["t"] >= FIT_FROM and fp["na"] >= 10 and fp["nb"] >= 10:
                Xf.append(X_of(fp))
                yf.append(1.0 if m["s1"] > m["s2"] else 0.0)
        elif m.get("o1") and m.get("o2") and fp["na"] >= 20 and fp["nb"] >= 20:
            rows.append((m, fp))
        if not m.get("bet_only"):
            seq += 1
            heapq.heappush(pend, (datetime.combine(m["day"], datetime.min.time()) + timedelta(days=1), seq, m))
    W = L.fit_logistic(np.array(Xf), np.array(yf))
    out = []
    for m, fp in rows:
        p = 1 / (1 + math.exp(-float(np.dot(W, X_of(fp)))))
        q1, q2, _ = L.novig(m["o1"], m["o2"])
        w = 1 if m["s1"] > m["s2"] else 0
        out.append({"o": m["o1"], "q": q1, "w": w, "t": m["t"], "m": m, "p": p})
        out.append({"o": m["o2"], "q": q2, "w": 1 - w, "t": m["t"], "m": m, "p": 1 - p})
    return out


lt = walk_late(late)
for thr in (0.05, 0.08):
    f = fav(lt, thr)
    L.cell("date-only results reach the ratings a day LATE, > %d%%" % (100 * thr), f, pool=sides, split=MID)
    L.cell("  timed rows only", [b for b in f if b["m"]["timed"]], pool=sides, split=MID)
    L.cell("  date-only rows only", [b for b in f if not b["m"]["timed"]], pool=sides, split=MID)
