"""THE 2026 RE-CHECK - does what 2021 showed ("the price is compressed: a favorite with the facts behind him wins more
than his price says") hold five years later, on a different price source?

    python3 study_2026.py <tt_2026.csv.gz> <tt_wtt.csv.gz>

PART 1 - the daily leagues, June - December 2026 (4,504 priced matches, 3,145 of them with the price read 3+ hours
before the start - the rest are thrown out, check_2026.py; mostly Setka Cup). No full results file exists for 2026, so no ratings: the facts are the ones the source saved BEFORE each
match - the head-to-head count (last 10 meetings) and each man's last 5.
  NOTE the source kept a match only for the side its own rule was looking at (home file / away file), not a random
  sample of the league - a price-vs-result check is still fair match by match.
PART 2 - the international tour (WTT), 10/2025 - 4/2026, 1,432 priced matches - the ratings model of 2021 re-fit on
tour results."""
import csv
import gzip
import math
import sys
from datetime import datetime

import numpy as np

import tt_lib as L

CELLS = []
R = []
with gzip.open(sys.argv[1], "rt", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        t = datetime.strptime(r["start"], "%Y-%m-%d %H:%M:%S")
        rd = datetime.strptime(r["read"], "%Y-%m-%d %H:%M:%S") if r["read"] else None
        o1, o2 = float(r["o1"]), float(r["o2"])
        if o1 <= 1 or o2 <= 1:
            continue
        R.append({"t": t, "lead": (t - rd).total_seconds() / 3600 if rd else None, "league": r["league"], "o1": o1,
                  "o2": o2, "w": 1 if r["win"] == "1" else 0, "n": int(r["h2h_n"]), "w1": int(r["h2h_w1"]),
                  "w2": int(r["h2h_w2"]), "f1": r["form1"], "f2": r["form2"], "focus": r["focus"]})
print("PART 1 - THE DAILY LEAGUES 2026: %d priced matches, %s -> %s" % (len(R), R[0]["t"], R[-1]["t"]))
# check_2026.py: a price read at / near the start is an IN-PLAY price (favorites at 1.35 or shorter read "after the
# start" won 41.5% where the price said 83.5%; read "0-3 h before" 67.1% vs 78.1% - the file's start times look like
# local European time against a UTC read stamp, so "0-3 h" still holds live matches; 3 h+ is clean: 78.4% vs 75.6%).
# Only prices read 3+ hours before the listed start are used.
ALL = len(R)
R = [m for m in R if m["lead"] is not None and m["lead"] >= 3]
print("kept (price read 3+ hours before the listed start): %d of %d" % (len(R), ALL))
ov = [L.novig(m["o1"], m["o2"])[2] for m in R]
print("vig: mean %.1f%%  median %.1f%%" % (100 * np.mean(ov), 100 * np.median(ov)))
MID = sorted(m["t"] for m in R)[len(R) // 2]
print("halves split at", MID)
sides = []
for m in R:
    q1, q2, _ = L.novig(m["o1"], m["o2"])
    d = m["w1"] + m["w2"]
    for s, o, q, w, hw, hl, fa, fb in ((1, m["o1"], q1, m["w"], m["w1"], m["w2"], m["f1"], m["f2"]),
                                       (2, m["o2"], q2, 1 - m["w"], m["w2"], m["w1"], m["f2"], m["f1"])):
        sides.append({"o": o, "q": q, "w": w, "t": m["t"], "m": m, "side": s, "hn": d, "hs": (hw / d) if d else None,
                      "fw": fa.count("W"), "fn": len(fa), "ow": fb.count("W"), "on": len(fb)})


def C(name, bets, pool=None, split=None):
    r = L.cell(name, bets, pool=pool or sides, split=split or MID)
    if r:
        CELLS.append(r)
    return r


C("every side (the vig)", sides)
for i in range(len(L.BANDS) - 1):
    C("price %.2f-%.2f" % (L.BANDS[i], L.BANDS[i + 1]), [b for b in sides if L.band_of(b["o"]) == i])
C("every favorite", [b for b in sides if b["q"] > 0.5])
C("every dog", [b for b in sides if b["q"] < 0.5])
C("first-listed player", [b for b in sides if b["side"] == 1])
for lg in ("Ukraine — Setka Cup", "Czech Republic — TT Cup"):
    C("favorites - " + lg[-9:], [b for b in sides if b["q"] > 0.5 and b["m"]["league"] == lg])
    C("dogs - " + lg[-9:], [b for b in sides if b["q"] < 0.5 and b["m"]["league"] == lg])
print("-- the facts behind a side (head to head of the last 10, the last 5)")
C("won 70%+ of 6+ meetings", [b for b in sides if b["hn"] >= 6 and b["hs"] >= 0.7])
C("won 70%+ of 6+ meetings, favorite", [b for b in sides if b["hn"] >= 6 and b["hs"] >= 0.7 and b["q"] > 0.5])
C("won 70%+ of 6+ meetings, dog", [b for b in sides if b["hn"] >= 6 and b["hs"] >= 0.7 and b["q"] < 0.5])
C("won 80%+ of 8+ meetings, favorite", [b for b in sides if b["hn"] >= 8 and b["hs"] >= 0.8 and b["q"] > 0.5])
C("lost 70%+ of 6+ meetings", [b for b in sides if b["hn"] >= 6 and b["hs"] <= 0.3])
C("last 5: 4+ wins vs 1 or fewer", [b for b in sides if b["fn"] == 5 and b["on"] == 5 and b["fw"] >= 4 and b["ow"] <= 1])
C("last 5: 1 or fewer wins vs 4+", [b for b in sides if b["fn"] == 5 and b["on"] == 5 and b["fw"] <= 1 and b["ow"] >= 4])
C("favorite + 70% h2h (6+) + better last 5", [b for b in sides if b["q"] > 0.5 and b["hn"] >= 6 and b["hs"] >= 0.7 and b["fn"] == 5 and b["on"] == 5 and b["fw"] > b["ow"]])
C("favorite at 1.60-2.00 + 70% h2h (6+)", [b for b in sides if 1.6 <= b["o"] < 2.0 and b["q"] > 0.5 and b["hn"] >= 6 and b["hs"] >= 0.7])
print("-- a small model on those facts + the price, fit on the first half, bet on the second half only")
ok = [m for m in R if m["w1"] + m["w2"] >= 3 and len(m["f1"]) == 5 and len(m["f2"]) == 5]


def xr(m):
    q1 = L.novig(m["o1"], m["o2"])[0]
    d = m["w1"] + m["w2"]
    return [1.0, L.logit(q1), (m["w1"] - m["w2"]) / (d + 4.0), (m["f1"].count("W") - m["f2"].count("W")) / 5.0]


X = np.array([xr(m) for m in ok])
y = np.array([float(m["w"]) for m in ok])
ts = np.array([m["t"] for m in ok])
h1, h2 = ts < MID, ts >= MID
w = L.fit_logistic(X[h1], y[h1])
wq = L.fit_logistic(X[h1][:, :2], y[h1])


def ll(p, yy):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return -np.mean(yy * np.log(p) + (1 - yy) * np.log(1 - p))


p2 = 1 / (1 + np.exp(-X[h2] @ w))
pq = 1 / (1 + np.exp(-X[h2][:, :2] @ wq))
print("   weights [const, price, h2h, last 5]:", np.round(w, 3), "| price alone:", np.round(wq, 3))
print("   second-half log loss: price + facts %.4f | price re-fit %.4f | raw price %.4f"
      % (ll(p2, y[h2]), ll(pq, y[h2]), ll(np.array([L.novig(m['o1'], m['o2'])[0] for m in ok])[h2], y[h2])))
sec = [m for m, f in zip(ok, h2) if f]
pool2 = [b for b in sides if b["t"] >= MID]
for thr in (0.0, 0.03, 0.06):
    bets = []
    for m, p in zip(sec, p2):
        q1, q2, _ = L.novig(m["o1"], m["o2"])
        for o, q, won, pm in ((m["o1"], q1, m["w"], p), (m["o2"], q2, 1 - m["w"], 1 - p)):
            if pm * o - 1 > thr:
                bets.append({"o": o, "q": q, "w": won, "t": m["t"]})
    C("2nd half: fitted value > %+.0f%%" % (100 * thr), bets, pool=pool2)
    C("2nd half: fitted value > %+.0f%%, favorites" % (100 * thr), [b for b in bets if b["q"] > 0.5], pool=pool2)
print("-- by how long before the start the price was read (favorites / dogs)")
for lo, hi in ((3, 6), (6, 10), (10, 99)):
    C("favorites, read %d-%d h before" % (lo, hi), [b for b in sides if b["q"] > 0.5 and b["m"]["lead"] is not None and lo <= b["m"]["lead"] < hi])

# ------------------------------------------------------------------ PART 2 - WTT
ms = L.load(sys.argv[2])
pr = [m for m in ms if m["o1"] and m["o2"] and m["o1"] > 1 and m["o2"] > 1]
FIRST = min(m["t"] for m in pr)
print("\nPART 2 - THE INTERNATIONAL TOUR: %d matches, %d priced from %s" % (len(ms), len(pr), FIRST))
ov = [L.novig(m["o1"], m["o2"])[2] for m in pr]
print("vig: mean %.1f%%  median %.1f%%" % (100 * np.mean(ov), 100 * np.median(ov)))
MIDW = sorted(m["t"] for m in pr)[len(pr) // 2]
ws = []
for m in pr:
    q1, q2, _ = L.novig(m["o1"], m["o2"])
    won = 1 if m["s1"] > m["s2"] else 0
    ws.append({"o": m["o1"], "q": q1, "w": won, "t": m["t"], "m": m})
    ws.append({"o": m["o2"], "q": q2, "w": 1 - won, "t": m["t"], "m": m})
C("WTT every side (the vig)", ws, pool=ws, split=MIDW)
for lo, hi in ((1.0, 1.25), (1.25, 1.6), (1.6, 2.0), (2.0, 3.0), (3.0, 1000)):
    C("WTT price %.2f-%.2f" % (lo, hi), [b for b in ws if lo <= b["o"] < hi], pool=ws, split=MIDW)


def Xw(f):
    return [1.0, f["dm"] / 400, f["ds"] / 400, f["form"], f["h2h"]]


Xf, yf, rows = [], [], []
for m, fp, fl in L.walk(ms, km=32.0):
    if m["t"] < FIRST:
        if fp["na"] >= 10 and fp["nb"] >= 10:
            Xf.append(Xw(fp))
            yf.append(1.0 if m["s1"] > m["s2"] else 0.0)
    elif m["o1"] and m["o2"] and m["o1"] > 1 and m["o2"] > 1:
        rows.append((m, fp))
print("   fit rows (tour results before the first priced match, both players 10+ matches): %d" % len(yf))
W = L.fit_logistic(np.array(Xf), np.array(yf))
okw = [(m, fp) for m, fp in rows if fp["na"] >= 15 and fp["nb"] >= 15]
print("   priced matches where the file knows both players (15+ earlier matches under the same name): %d of %d" % (len(okw), len(rows)))
if okw:
    yy = np.array([1.0 if m["s1"] > m["s2"] else 0.0 for m, _ in okw])
    qq = np.array([L.novig(m["o1"], m["o2"])[0] for m, _ in okw])
    pm = np.array([1 / (1 + math.exp(-float(np.dot(W, Xw(fp))))) for _, fp in okw])
    print("   log loss: the price %.4f | the model %.4f" % (ll(qq, yy), ll(pm, yy)))
    bets = []
    for (m, fp), p in zip(okw, pm):
        q1, q2, _ = L.novig(m["o1"], m["o2"])
        won = 1 if m["s1"] > m["s2"] else 0
        for o, q, wn, pp in ((m["o1"], q1, won, p), (m["o2"], q2, 1 - won, 1 - p)):
            bets.append({"o": o, "q": q, "w": wn, "t": m["t"], "v": pp * o - 1})
    for thr in (0.0, 0.05, 0.10):
        C("WTT model value > %+.0f%%" % (100 * thr), [b for b in bets if b["v"] > thr], pool=ws, split=MIDW)
        C("WTT model value > %+.0f%%, favorites" % (100 * thr), [b for b in bets if b["v"] > thr and b["q"] > 0.5], pool=ws, split=MIDW)
print("\ncells read: %d" % len(CELLS))
