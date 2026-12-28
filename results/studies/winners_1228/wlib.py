"""12/28 PICK WINNERS - the shared loader / tables for the football rows (rig.py -> ~/.cache/d503_winners1228/rows) and
the rebuild's hockey / NBA / college hoops rows (~/.cache/d503_rebuild1228/rows). Seasons run July 1 -> June 30.
The two HALVES of the standing bar: football A = 2018-21 (four seasons), B = 2022-26 (five; 2026 = this season);
the NBA / hockey A = 2018-22, B = 2023-26."""
import glob, json, math, os, random, sys
from collections import defaultdict
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "rebuild_1228"))
import hlib  # noqa: E402
from hlib import pm, flat, st, worst, slope, season  # noqa: E402,F401

W = os.path.expanduser("~/.cache/d503_winners1228/rows")
SPLIT = {"nfl": 2022, "ncaaf": 2022, "nba": 2023, "nhl": 2023, "ncaab": 2025}


def load(prefix, where=W, markets=("ml",)):
    out, seen = [], set()
    for f in sorted(glob.glob(f"{where}/{prefix}*.jsonl")):
        for l in open(f):
            try:
                r = json.loads(l)
            except ValueError:
                continue
            if r.get("result") not in ("won", "lost") or r["market"] not in markets:
                continue
            k = (r["gid"], r["side"], r["market"])
            if k in seen:
                continue
            seen.add(k)
            r["y"] = 1 if r["result"] == "won" else 0
            r["sea"] = season(r["date"])
            r["half"] = "A" if r["sea"] < SPLIT[r["league"]] else "B"
            out.append(r)
    return out


def f(o):
    return f"{o['w']:4d}-{o['n'] - o['w']:<4d} exp {o['e' if 'e' in o else 'exp']:6.1f} z{o['z']:+5.2f} {o['roi']:+6.1f}%" if o else "      -"


def placebo(rs, pool, n=2000, seed=7, matched=True):
    """how many of n draws from pool do at least as well (as badly, for a losing set) as rs on won - expected.
    matched: each side is swapped for a random pool side within 3 points of win chance of it (a price-matched draw)."""
    if not rs or not pool:
        return None
    rnd = random.Random(seed)
    tgt = sum(r["y"] - pm(r) for r in rs)
    if matched:
        bk = defaultdict(list)
        for r in pool:
            bk[int(pm(r) * 100 / 3)].append(r)
        def draw():
            t = 0.0
            for r in rs:
                b = bk.get(int(pm(r) * 100 / 3)) or pool
                q = rnd.choice(b)
                t += q["y"] - pm(q)
            return t
    else:
        k = len(rs)
        def draw():
            return sum(q["y"] - pm(q) for q in rnd.sample(pool, min(k, len(pool))))
    c = 0
    for _ in range(n):
        t = draw()
        if (t >= tgt) if tgt >= 0 else (t <= tgt):
            c += 1
    return c


def line(name, rs, say=print, w=58, pool=None):
    a = st(rs)
    if not a:
        say(f"  {name:{w}s} -")
        return None
    A, B = st([r for r in rs if r["half"] == "A"]), st([r for r in rs if r["half"] == "B"])
    seas = defaultdict(list)
    for r in rs:
        seas[r["sea"]].append(r)
    up = sum(1 for v in seas.values() if sum(flat(r) for r in v) > 0)
    b = st(rs, 1.0)
    h = lambda o: f"{o['w']}-{o['n'] - o['w']} {o['roi']:+.1f}% (z{o['z']:+.1f})" if o else "-"
    pl = ""
    if pool is not None and a["n"] >= 20:
        pl = f" | placebo {placebo(rs, pool)}/2000"
    say(f"  {name:{w}s} {f(a)} | A {h(A)} | B {h(B)} | seas up {up}/{len(seas)} | 1pt worse {b['roi']:+.1f}%{pl}")
    return a


def tee(path):
    out = open(path, "w")
    def say(*a):
        s = " ".join(str(x) for x in a)
        print(s)
        out.write(s + "\n")
        out.flush()
    return say
