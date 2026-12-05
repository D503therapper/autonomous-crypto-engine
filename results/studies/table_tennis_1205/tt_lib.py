"""Shared pieces of the table tennis study: reading the built file, the walk-forward ratings / features (no look-ahead),
a small logistic regression, and the bet-cell report (wins vs what the price expected, ROI, halves, weeks, placebo,
a point worse)."""
import csv
import gzip
import heapq
import math
import random
from collections import defaultdict
from datetime import datetime, timedelta

import numpy as np

DONE_MIN = 30          # a timed match's result is known to later matches 30 minutes after its start
PT_WORSE = 0.01        # "a point worse than the price": the price's own win chance + 1 point


def load(path):
    out = []
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            st = r["start"] if len(r["start"]) > 10 else r["start"] + " 00:00:00"
            t = datetime.strptime(st, "%Y-%m-%d %H:%M:%S")
            timed = st[11:] != "00:00:00"
            sets = [tuple(int(x) for x in s.split("-")) for s in r["sets"].split()] if r.get("sets") else []
            out.append({"id": r["id"], "league": r["league"], "g": r["gender"], "t": t, "timed": timed,
                        "day": t.date(), "p1": r["p1"] + "|" + r["gender"], "p2": r["p2"] + "|" + r["gender"],
                        "s1": int(r["s1"]), "s2": int(r["s2"]), "sets": sets,
                        "o1": float(r["o1"]) if r.get("o1") else None, "o2": float(r["o2"]) if r.get("o2") else None})
    out.sort(key=lambda m: (m["t"], m["id"]))
    return out


def expd(d):
    return 1.0 / (1.0 + 10 ** (-d / 400.0))


class State:
    """Everything known about the players at a moment. Two copies are run: 'prior' (results through YESTERDAY only -
    safe whatever hour the price was taken) and 'live' (plus today's finished matches - only fair against a price
    taken minutes before the match, which this data can't show)."""

    def __init__(self, km=24.0, ks=10.0, kp=60.0):
        self.km, self.ks, self.kp = km, ks, kp
        self.rm = defaultdict(lambda: 1500.0)       # match Elo
        self.rs = defaultdict(lambda: 1500.0)       # set Elo
        self.rp = defaultdict(lambda: 1500.0)       # point-share Elo
        self.n = defaultdict(int)
        self.h2h = defaultdict(lambda: [0, 0])      # (a, b) sorted -> [a wins, b wins]
        self.last = defaultdict(list)               # player -> last results (1 / 0), newest last
        self.today = defaultdict(list)              # player -> [(start, won, sets played, opp)] of the current day
        self.today_day = {}

    def feats(self, m):
        a, b = m["p1"], m["p2"]
        k = (a, b) if a < b else (b, a)
        h = self.h2h[k]
        ha, hb = (h[0], h[1]) if a < b else (h[1], h[0])
        la, lb = self.last[a][-10:], self.last[b][-10:]
        fa = (sum(la) + 2.5) / (len(la) + 5.0)
        fb = (sum(lb) + 2.5) / (len(lb) + 5.0)
        ta = self.today[a] if self.today_day.get(a) == m["day"] else []
        tb = self.today[b] if self.today_day.get(b) == m["day"] else []
        return {"dm": self.rm[a] - self.rm[b], "ds": self.rs[a] - self.rs[b], "dp": self.rp[a] - self.rp[b],
                "na": self.n[a], "nb": self.n[b], "ha": ha, "hb": hb, "form": fa - fb,
                "h2h": (ha - hb) / (ha + hb + 4.0), "ta": list(ta), "tb": list(tb)}

    def update(self, m):
        a, b = m["p1"], m["p2"]
        w = 1.0 if m["s1"] > m["s2"] else 0.0
        e = expd(self.rm[a] - self.rm[b])
        d = self.km * (w - e)
        self.rm[a] += d
        self.rm[b] -= d
        ns = m["s1"] + m["s2"]
        if ns:
            e = expd(self.rs[a] - self.rs[b])
            d = self.ks * (m["s1"] - ns * e)
            self.rs[a] += d
            self.rs[b] -= d
        if m["sets"]:
            pa = sum(s[0] for s in m["sets"])
            pb = sum(s[1] for s in m["sets"])
            if pa + pb:
                e = 0.5 + (expd(self.rp[a] - self.rp[b]) - 0.5) * 0.25      # a point share lives near 0.5
                d = self.kp * 4.0 * (pa / (pa + pb) - e)
                self.rp[a] += d
                self.rp[b] -= d
        self.n[a] += 1
        self.n[b] += 1
        k = (a, b) if a < b else (b, a)
        self.h2h[k][0 if (w == 1.0) == (a < b) else 1] += 1
        self.last[a].append(int(w))
        self.last[b].append(int(1 - w))
        for p, won, opp in ((a, int(w), b), (b, int(1 - w), a)):
            if self.today_day.get(p) != m["day"]:
                self.today_day[p] = m["day"]
                self.today[p] = []
            self.today[p].append((m["t"], won, ns, opp))


def walk(ms, **kw):
    """Yield (match, prior-day features, live features) in time order with no look-ahead: a timed match's result
    reaches the live state DONE_MIN after its start; an untimed one (date only) reaches it at the next midnight;
    the prior state takes every result at the next midnight."""
    prior, live = State(**kw), State(**kw)
    pend_live, pend_prior = [], []
    seq = 0
    for m in ms:
        t = m["t"]
        while pend_live and pend_live[0][0] <= t:
            live.update(heapq.heappop(pend_live)[2])
        while pend_prior and pend_prior[0][0] <= t:
            prior.update(heapq.heappop(pend_prior)[2])
        yield m, prior.feats(m), live.feats(m)
        seq += 1
        midnight = datetime.combine(m["day"], datetime.min.time()) + timedelta(days=1)
        heapq.heappush(pend_prior, (midnight, seq, m))
        heapq.heappush(pend_live, (t + timedelta(minutes=DONE_MIN) if m["timed"] else midnight, seq, m))


def logit(p):
    return math.log(p / (1 - p))


def fit_logistic(X, y, l2=1e-3, it=50):
    X = np.asarray(X, float)
    y = np.asarray(y, float)
    w = np.zeros(X.shape[1])
    for _ in range(it):
        p = 1 / (1 + np.exp(-X @ w))
        g = X.T @ (p - y) + l2 * w
        H = (X * (p * (1 - p))[:, None]).T @ X + l2 * np.eye(X.shape[1])
        step = np.linalg.solve(H, g)
        w -= step
        if np.abs(step).max() < 1e-8:
            break
    return w


def novig(o1, o2):
    a, b = 1 / o1, 1 / o2
    return a / (a + b), b / (a + b), a + b - 1


def cell(name, bets, pool=None, split=None, n_placebo=2000, seed=7, show=True):
    """bets: [{"o": decimal price, "q": the price's no-vig win chance, "w": 1 / 0, "t": datetime}].
    Report: W-L, wins vs what the price expected (z), ROI at the price, a point worse, the two halves by time, weeks
    up, and a placebo - how often a random set of the same size drawn from `pool` with the same price mix does as
    well."""
    n = len(bets)
    if n == 0:
        if show:
            print("%-58s n=0" % name)
        return None
    w = sum(b["w"] for b in bets)
    exp = sum(b["q"] for b in bets)
    var = sum(b["q"] * (1 - b["q"]) for b in bets)
    z = (w - exp) / math.sqrt(var) if var else 0.0
    roi = sum(b["w"] * b["o"] - 1 for b in bets) / n

    def worse(b):                                  # the same bet at a price one point of win chance worse
        return 1.0 / (1.0 / b["o"] + PT_WORSE)
    roi_w = sum(b["w"] * worse(b) - 1 for b in bets) / n
    bets = sorted(bets, key=lambda b: b["t"])
    if split is None:
        h1, h2 = bets[: n // 2], bets[n // 2:]
    else:
        h1, h2 = [b for b in bets if b["t"] < split], [b for b in bets if b["t"] >= split]

    def r(x):
        return (sum(b["w"] * b["o"] - 1 for b in x) / len(x)) if x else float("nan")
    wk = defaultdict(list)
    for b in bets:
        wk[b["t"].isocalendar()[:2]].append(b)
    wk = {k: v for k, v in wk.items() if len(v) >= 10}
    up = sum(1 for v in wk.values() if r(v) > 0)
    pl = None
    if pool is not None and n >= 30:
        rnd = random.Random(seed)
        bands = defaultdict(list)
        for b in pool:
            bands[band_of(b["o"])].append(b["w"] * b["o"] - 1)
        need = defaultdict(int)
        for b in bets:
            need[band_of(b["o"])] += 1
        tot = roi * n
        hit = 0
        for _ in range(n_placebo):
            s = 0.0
            for k, c in need.items():
                arr = bands[k]
                s += sum(arr[rnd.randrange(len(arr))] for _ in range(c))
            if s >= tot:
                hit += 1
        pl = hit
    out = {"name": name, "n": n, "w": w, "exp": exp, "z": z, "roi": roi, "roi_w": roi_w, "h1": r(h1), "h2": r(h2),
           "n1": len(h1), "n2": len(h2), "wk_up": up, "wk": len(wk), "placebo": pl}
    if show:
        print("%-58s %5d  %4d-%-4d exp %6.1f z %+5.2f  ROI %+6.1f%%  pt worse %+6.1f%%  halves %+6.1f%% (%d) / %+6.1f%% (%d)  wks %d/%d  placebo %s"
              % (name[:58], n, w, n - w, exp, z, 100 * roi, 100 * roi_w, 100 * out["h1"], len(h1), 100 * out["h2"],
                 len(h2), up, len(wk), "-" if pl is None else "%d/%d" % (pl, n_placebo)))
    return out


BANDS = [1.0, 1.25, 1.4, 1.55, 1.7, 1.85, 2.0, 2.2, 2.5, 3.0, 4.0, 1000.0]


def band_of(o):
    for i in range(len(BANDS) - 1):
        if BANDS[i] <= o < BANDS[i + 1]:
            return i
    return len(BANDS) - 2
