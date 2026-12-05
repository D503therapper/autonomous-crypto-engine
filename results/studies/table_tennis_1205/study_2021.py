"""THE 2020-21 STUDY - Setka Cup / TT Cup / Win Cup / Liga Pro (Russia), 12/23/2020 - 4/15/2021.
68,090 finished matches (ratings), 12,392 with the one pre-match moneyline Flashscore showed (1/28 - 4/14/2021).

    python3 study_2021.py <tt_2021.csv.gz>

A. the plain market: the vig, favorite / longshot by price band, first-listed player, league
B. the model: walk-forward ratings (match / set / point Elo, form, head-to-head) fit on results BEFORE any priced
   match (12/23 - 1/27), frozen, then read against the price
C. the cells (counted at the end), each on the standing bar
Every "prior" feature uses results through the day BEFORE the match only (safe whatever hour the price was taken);
"live" features add the same day's finished matches and are fair only against a price taken minutes before the match -
which this file cannot show, so they are reported apart and never called an edge."""
import math
import sys
from collections import defaultdict
from datetime import datetime

import numpy as np

import tt_lib as L

ms = L.load(sys.argv[1])
FIRST_PRICED = min(m["t"] for m in ms if m["o1"])
FIT_FROM = datetime(2021, 1, 5)
print("matches", len(ms), "priced", sum(1 for m in ms if m["o1"]), "first priced", FIRST_PRICED)

# ------------------------------------------------------------------ A. the plain market
pr = [m for m in ms if m["o1"] and m["o2"] and m["o1"] > 1 and m["o2"] > 1]
ov = [L.novig(m["o1"], m["o2"])[2] for m in pr]
print("\nA. THE PLAIN MARKET")
print("vig (both sides' implied chances - 1): mean %.1f%%  median %.1f%%  10th-90th pct %.1f%% - %.1f%%"
      % (100 * np.mean(ov), 100 * np.median(ov), 100 * np.percentile(ov, 10), 100 * np.percentile(ov, 90)))
print("by league:", {k: (n, "%.1f%%" % (100 * v / n)) for k, (n, v) in
                    {lg: (sum(1 for m in pr if m["league"] == lg),
                          sum(L.novig(m["o1"], m["o2"])[2] for m in pr if m["league"] == lg))
                     for lg in sorted({m["league"] for m in pr})}.items()})
MID = sorted(m["t"] for m in pr)[len(pr) // 2]
print("halves split at", MID)
sides = []           # every priced side as a bet
for m in pr:
    q1, q2, _ = L.novig(m["o1"], m["o2"])
    w = 1 if m["s1"] > m["s2"] else 0
    sides.append({"o": m["o1"], "q": q1, "w": w, "t": m["t"], "m": m, "side": 1})
    sides.append({"o": m["o2"], "q": q2, "w": 1 - w, "t": m["t"], "m": m, "side": 2})
CELLS = []


def C(name, bets, show=True):
    r = L.cell(name, bets, pool=sides, split=MID, show=show)
    if r:
        CELLS.append(r)
    return r


C("every side (the vig)", sides)
print("-- favorite / longshot by price band (decimal price)")
for i in range(len(L.BANDS) - 1):
    C("price %.2f-%.2f" % (L.BANDS[i], L.BANDS[i + 1]), [b for b in sides if L.band_of(b["o"]) == i])
C("every favorite (shorter price)", [b for b in sides if b["o"] < (b["m"]["o2"] if b["side"] == 1 else b["m"]["o1"])])
C("every dog (longer price)", [b for b in sides if b["o"] > (b["m"]["o2"] if b["side"] == 1 else b["m"]["o1"])])
C("first-listed player", [b for b in sides if b["side"] == 1])
for lg in sorted({m["league"] for m in pr}):
    C("favorites - " + lg, [b for b in sides if b["m"]["league"] == lg and b["q"] > 0.5])
    C("dogs - " + lg, [b for b in sides if b["m"]["league"] == lg and b["q"] < 0.5])
C("women - favorites", [b for b in sides if b["m"]["g"] == "2" and b["q"] > 0.5])
C("women - dogs", [b for b in sides if b["m"]["g"] == "2" and b["q"] < 0.5])

# ------------------------------------------------------------------ B. the model
print("\nB. THE MODEL (fit on results before the first priced match, frozen)")


def X_of(f):
    return [1.0, f["dm"] / 400, f["ds"] / 400, f["dp"] / 400, f["form"], f["h2h"]]


best = None
for km in (16.0, 24.0, 32.0, 48.0):
    Xf, yf = [], []
    for m, fp, fl in L.walk([m for m in ms if m["t"] < FIRST_PRICED], km=km):
        if m["t"] >= FIT_FROM and fp["na"] >= 10 and fp["nb"] >= 10:
            Xf.append(X_of(fp))
            yf.append(1.0 if m["s1"] > m["s2"] else 0.0)
    Xf, yf = np.array(Xf), np.array(yf)
    cut = len(yf) * 2 // 3                       # fit on the first two thirds, score the last third (results only)
    w = L.fit_logistic(Xf[:cut], yf[:cut])
    p = 1 / (1 + np.exp(-Xf[cut:] @ w))
    ll = -np.mean(yf[cut:] * np.log(p) + (1 - yf[cut:]) * np.log(1 - p))
    acc = np.mean((p > 0.5) == (yf[cut:] > 0.5))
    print("  match-Elo K %.0f: %d fit rows, held third log loss %.4f, picks the winner %.1f%%" % (km, len(yf), ll, 100 * acc))
    if best is None or ll < best[0]:
        best = (ll, km, L.fit_logistic(Xf, yf))
_, KM, W = best
print("  kept K", KM, "weights [const, match Elo, set Elo, point Elo, form, h2h]:", np.round(W, 3))
# the live copy's weights (same recipe on the live features)
Xl, yl = [], []
rows = []
for m, fp, fl in L.walk(ms, km=KM):
    if m["t"] < FIRST_PRICED:
        if m["t"] >= FIT_FROM and fl["na"] >= 10 and fl["nb"] >= 10:
            Xl.append(X_of(fl))
            yl.append(1.0 if m["s1"] > m["s2"] else 0.0)
    elif m["o1"] and m["o2"] and m["o1"] > 1 and m["o2"] > 1:
        rows.append((m, fp, fl))
WL = L.fit_logistic(np.array(Xl), np.array(yl))


def sig(x):
    return 1 / (1 + math.exp(-x))


ok = [(m, fp, fl) for m, fp, fl in rows if fp["na"] >= 20 and fp["nb"] >= 20]
print("  priced matches %d, both players 20+ earlier matches: %d" % (len(rows), len(ok)))
y = np.array([1.0 if m["s1"] > m["s2"] else 0.0 for m, _, _ in ok])
qm = np.array([L.novig(m["o1"], m["o2"])[0] for m, _, _ in ok])
pp = np.array([sig(float(np.dot(W, X_of(fp)))) for _, fp, _ in ok])
pl = np.array([sig(float(np.dot(WL, X_of(fl)))) for _, _, fl in ok])


def ll(p, yy):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return -np.mean(yy * np.log(p) + (1 - yy) * np.log(1 - p))


print("  log loss (lower = better): the price %.4f | model, prior-day %.4f | model, live %.4f | a coin %.4f"
      % (ll(qm, y), ll(pp, y), ll(pl, y), math.log(2)))
print("  picks the winner: the price %.1f%% | prior-day model %.1f%% | live model %.1f%%"
      % (100 * np.mean((qm > 0.5) == (y > 0.5)), 100 * np.mean((pp > 0.5) == (y > 0.5)), 100 * np.mean((pl > 0.5) == (y > 0.5))))
ts = np.array([m["t"] for m, _, _ in ok])
h1, h2 = ts < MID, ts >= MID
for nm, p in (("prior-day", pp), ("live", pl)):
    Xc = np.column_stack([np.ones(len(y)), np.log(qm / (1 - qm)), np.log(p / (1 - p))])
    wc = L.fit_logistic(Xc[h1], y[h1])
    pc = 1 / (1 + np.exp(-Xc[h2] @ wc))
    wq = L.fit_logistic(Xc[h1][:, :2], y[h1])
    pq = 1 / (1 + np.exp(-Xc[h2][:, :2] @ wq))
    print("  price + %s model, fit on the first half, scored on the second: weights [const, price, model] %s -> log loss %.4f vs the price alone (re-fit) %.4f, raw price %.4f"
          % (nm, np.round(wc, 3), ll(pc, y[h2]), ll(pq, y[h2]), ll(qm[h2], y[h2])))

# ------------------------------------------------------------------ C. the cells
print("\nC. THE CELLS  (ROI at the posted price; 'exp' = wins the no-vig price expected)")


def side_bets(sel):
    """sel(m, fp, fl, side, p_prior, p_live, q) -> True to bet that side"""
    out = []
    for i, (m, fp, fl) in enumerate(ok):
        q1, q2, _ = L.novig(m["o1"], m["o2"])
        w = 1 if m["s1"] > m["s2"] else 0
        for side, o, q, won, p_p, p_l in ((1, m["o1"], q1, w, pp[i], pl[i]), (2, m["o2"], q2, 1 - w, 1 - pp[i], 1 - pl[i])):
            if sel(m, fp, fl, side, p_p, p_l, q, o):
                out.append({"o": o, "q": q, "w": won, "t": m["t"], "m": m, "side": side})
    return out


print("-- the prior-day model against the price (value = model chance x price - 1)")
for thr in (0.0, 0.05, 0.10, 0.20):
    C("prior model value > %+.0f%%" % (100 * thr), side_bets(lambda m, fp, fl, s, a, b, q, o, t=thr: a * o - 1 > t))
for thr in (0.03, 0.06, 0.10):
    C("prior model %d+ pts over the no-vig price" % (100 * thr), side_bets(lambda m, fp, fl, s, a, b, q, o, t=thr: a - q > t))
C("prior model value > 5%, favorites", side_bets(lambda m, fp, fl, s, a, b, q, o: a * o - 1 > 0.05 and q > 0.5))
C("prior model value > 5%, dogs", side_bets(lambda m, fp, fl, s, a, b, q, o: a * o - 1 > 0.05 and q < 0.5))
for lg in sorted({m["league"] for m in pr}):
    C("prior model value > 5% - " + lg, side_bets(lambda m, fp, fl, s, a, b, q, o, g=lg: a * o - 1 > 0.05 and m["league"] == g))
print("-- blended (price + prior model, weights fit on the first half) - the second half only is out of sample")
Xc = np.column_stack([np.ones(len(y)), np.log(qm / (1 - qm)), np.log(pp / (1 - pp))])
wc = L.fit_logistic(Xc[h1], y[h1])
pb = 1 / (1 + np.exp(-Xc @ wc))
for thr in (0.0, 0.03):
    out = []
    for i, (m, fp, fl) in enumerate(ok):
        q1, q2, _ = L.novig(m["o1"], m["o2"])
        w = 1 if m["s1"] > m["s2"] else 0
        for side, o, q, won, p in ((1, m["o1"], q1, w, pb[i]), (2, m["o2"], q2, 1 - w, 1 - pb[i])):
            if p * o - 1 > thr:
                out.append({"o": o, "q": q, "w": won, "t": m["t"], "m": m, "side": side})
    C("blend value > %+.0f%% (2nd half = out of sample)" % (100 * thr), out)

print("-- head to head (prior days)")


def h2h_sel(lo, n):
    def f(m, fp, fl, s, a, b, q, o):
        ha, hb = (fp["ha"], fp["hb"]) if s == 1 else (fp["hb"], fp["ha"])
        return ha + hb >= n and ha / (ha + hb) >= lo
    return f


C("won 70%+ of 5+ meetings", side_bets(h2h_sel(0.7, 5)))
C("won 70%+ of 5+ meetings, as the dog", side_bets(lambda m, fp, fl, s, a, b, q, o: h2h_sel(0.7, 5)(m, fp, fl, s, a, b, q, o) and q < 0.5))
C("won 80%+ of 8+ meetings", side_bets(h2h_sel(0.8, 8)))
C("lost 70%+ of 5+ meetings (the other side of it)", side_bets(lambda m, fp, fl, s, a, b, q, o: h2h_sel(0.7, 5)(m, fp, fl, 3 - s, a, b, q, o)))

print("-- LIVE cells (same-day results known) - fair only against a price taken minutes before the match; NOT an edge claim")
for thr in (0.05, 0.10):
    C("LIVE model value > %+.0f%%" % (100 * thr), side_bets(lambda m, fp, fl, s, a, b, q, o, t=thr: b * o - 1 > t))


def today(fl, s):
    return fl["ta"] if s == 1 else fl["tb"]


def timed_sel(fn):
    return lambda m, fp, fl, s, a, b, q, o: m["timed"] and fn(m, today(fl, s), today(fl, 3 - s), q)


for k in (0, 1, 2, 3):
    C("LIVE: player's match #%d of the day%s" % (k + 1, "+" if k == 3 else ""),
      side_bets(timed_sel(lambda m, me, opp, q, k=k: (len(me) == k if k < 3 else len(me) >= 3))))
C("LIVE: fresh (first match) vs a man on his 3rd+", side_bets(timed_sel(lambda m, me, opp, q: len(me) == 0 and len(opp) >= 2)))
C("LIVE: on his 3rd+ vs a fresh man", side_bets(timed_sel(lambda m, me, opp, q: len(me) >= 2 and len(opp) == 0)))
C("LIVE: played inside the last 45 min, the other man didn't", side_bets(timed_sel(
    lambda m, me, opp, q: bool(me) and (m["t"] - me[-1][0]).total_seconds() <= 45 * 60
    and not (opp and (m["t"] - opp[-1][0]).total_seconds() <= 45 * 60))))
C("LIVE: won all (2+) today", side_bets(timed_sel(lambda m, me, opp, q: len(me) >= 2 and all(x[1] for x in me))))
C("LIVE: lost all (2+) today", side_bets(timed_sel(lambda m, me, opp, q: len(me) >= 2 and not any(x[1] for x in me))))
C("LIVE: lost all (2+) today, as the dog", side_bets(timed_sel(lambda m, me, opp, q: len(me) >= 2 and not any(x[1] for x in me) and q < 0.5)))
C("LIVE: last match went 5 sets", side_bets(timed_sel(lambda m, me, opp, q: bool(me) and me[-1][2] == 5)))


def rematch(win):
    def f(m, fp, fl, s, a, b, q, o):
        if not m["timed"]:
            return False
        me = today(fl, s)
        opp_name = m["p2"] if s == 1 else m["p1"]
        prev = [x for x in me if x[3] == opp_name]
        return bool(prev) and prev[-1][1] == win
    return f


C("LIVE: same-day rematch, won the first one", side_bets(rematch(1)))
C("LIVE: same-day rematch, lost the first one", side_bets(rematch(0)))

print("-- time of day (the file's clock, UTC-5), favorites / dogs")
for lo, hi in ((0, 6), (6, 12), (12, 18), (18, 24)):
    C("favorites %02d-%02d h" % (lo, hi), [b for b in sides if b["m"]["timed"] and lo <= b["m"]["t"].hour < hi and b["q"] > 0.5])
    C("dogs %02d-%02d h" % (lo, hi), [b for b in sides if b["m"]["timed"] and lo <= b["m"]["t"].hour < hi and b["q"] < 0.5])

print("\ncells read: %d" % len(CELLS))
good = [c for c in CELLS if c["n"] >= 100 and c["roi"] > 0 and c["h1"] > 0 and c["h2"] > 0]
print("cells with 100+ bets, ROI > 0 and BOTH halves > 0: %d" % len(good))
for c in good:
    print("   ", c["name"], c["n"], "ROI %+.1f%%" % (100 * c["roi"]), "pt worse %+.1f%%" % (100 * c["roi_w"]), "placebo", c["placebo"], "z %+.2f" % c["z"])
zs = sorted(CELLS, key=lambda c: -c["z"])[:5]
print("biggest z (wins over the price's expectation):", [(c["name"], round(c["z"], 2), c["n"]) for c in zs])
zs = sorted(CELLS, key=lambda c: c["z"])[:5]
print("most negative z:", [(c["name"], round(c["z"], 2), c["n"]) for c in zs])
