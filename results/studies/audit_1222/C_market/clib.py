"""12/22 audit, part C - the market, the number and the timing. Shared helpers (data on disk only, no requests)."""
import bisect
import csv
import glob
import json
import math
import os
import random
from collections import defaultdict
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
DATA = os.path.join(ROOT, "data", "sports")


def T(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def dec(o):
    o = float(o)
    return 1 + (o / 100 if o > 0 else 100 / -o)


def imp(o):
    return 1 / dec(o)


def novig(o_me, o_opp):
    a, b = imp(o_me), imp(o_opp)
    return a / (a + b)


def hold(o1, o2):
    return imp(o1) + imp(o2) - 1


def tape():
    """game id -> list of rows (time-sorted): {t, s, h, a, sp, spo}"""
    out = defaultdict(list)
    for f in sorted(glob.glob(os.path.join(DATA, "line_history", "2026-*.jsonl"))):
        for ln in open(f):
            ln = ln.strip()
            if not ln:
                continue
            try:
                r = json.loads(ln)
            except Exception:
                continue
            out[r["g"]].append(r)
    for g in out:
        out[g].sort(key=lambda r: r["t"])
    return out


def ok(r, need):
    v = r.get(need)
    if v is None or v == "":
        return False
    try:
        float(v)
        return True
    except Exception:
        return False


def at(rows, when, need="h"):
    """the last tape row at or before `when` (iso) that carries `need`"""
    best = None
    for r in rows:
        if r["t"] > when:
            break
        if ok(r, need):
            best = r
    return best


def first(rows, need="h"):
    for r in rows:
        if ok(r, need):
            return r
    return None


def close(rows, need="h"):
    """the last row before the start"""
    best = None
    for r in rows:
        s = r.get("s")
        if s and r["t"] >= s:
            break
        if ok(r, need):
            best = r
    return best


def ml(r, side):
    if r is None or r.get("h") is None or r.get("a") is None:
        return None
    return (r["h"], r["a"]) if side == "home" else (r["a"], r["h"])


def iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%MZ")


def games(league, years=None):
    out = {}
    for f in sorted(glob.glob(os.path.join(DATA, "games", league, "*.csv"))):
        if years and os.path.basename(f)[:4] not in years:
            continue
        for r in csv.DictReader(open(f)):
            out[r["id"]] = r
    return out


def stat(pf):
    """pf = list of per-unit profits. -> n, roi, z"""
    n = len(pf)
    if not n:
        return 0, 0.0, 0.0
    m = sum(pf) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in pf) / max(1, n - 1))
    return n, m, (m / (sd / math.sqrt(n)) if sd else 0.0)


def fmt(pf, wins=None):
    n, m, z = stat(pf)
    w = sum(1 for x in pf if x > 0) if wins is None else wins
    return f"{w}-{n - w} {m * 100:+.1f}% on {n} (z {z:+.1f})"


class Out:
    def __init__(self, name):
        self.name, self.lines = name, []

    def __call__(self, s=""):
        print(s)
        self.lines.append(str(s))

    def save(self):
        open(os.path.join(HERE, self.name), "w").write("\n".join(self.lines) + "\n")
