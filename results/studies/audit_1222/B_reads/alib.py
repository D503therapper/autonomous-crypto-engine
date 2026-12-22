"""12/22 FULL ENGINE AUDIT, part B (the reads and the weights) - the shared loader. Data on disk only, nothing pulled.
ROWS  = the replay board's candidate rows (dogs_1117/funnel6.py + dogs_1217 chunk): every MONEYLINE candidate of every
        board day 2023-10-01 -> 2026-12-15 the way today's code reads it at the CLOSING price, no injury reports
        (~/.cache/d503_dogs1117/rows/f[A-D]0.jsonl + ~/.cache/d503_dogs1217/fE0.jsonl - never the repo).
STACK = the college hoops spread sides (daily_1217/funnel7.py rows, 2021-22 -> 12/16/2026, ~/.cache/d503_daily1217/rows).
Seasons run July 1 -> June 30: S23 / S24 = train (the weights were fit with these seen), S25 = held (the later half, not
clean either - most weights were built Oct-Dec 2026 on studies that read it), NOW = 2026-07-01 on, the only stretch
nothing was fit on (and only partly: weights wired in December saw October / November)."""
import glob, json, math, os, random
from collections import defaultdict

CACHE = os.path.expanduser("~/.cache")


def season(d):
    y = int(d[:4])
    return y if d[5:] >= "07-01" else y - 1


def half(d):
    s = season(d)
    return "train" if s <= 2024 else "held" if s == 2025 else "now"


def load(stack=False):
    fs = sorted(glob.glob(f"{CACHE}/d503_daily1217/rows/s*.jsonl")) if stack else \
        sorted(glob.glob(f"{CACHE}/d503_dogs1117/rows/f*0.jsonl")) + [f"{CACHE}/d503_dogs1217/fE0.jsonl"]
    out, seen = [], set()
    for f in fs:
        for l in open(f):
            r = json.loads(l)
            if r.get("result") not in ("won", "lost"):
                continue
            k = (r["gid"], r["side"], r["market"])
            if k in seen:
                continue
            seen.add(k)
            r["y"] = 1 if r["result"] == "won" else 0
            r["sea"], r["half"] = season(r["date"]), half(r["date"])
            r["own"] = (r["edge_own"] + 1) / r["dec"] if r.get("edge_own") is not None else None
            out.append(r)
    return out


def flat(r, pts=0.0):
    """net at 1u at the closing price; pts = points of win chance worse than the close (the standing bar's check)"""
    dec = r["dec"]
    if pts:
        q = min(0.97, 1 / dec + pts / 100)
        dec = 1 / q
    return dec - 1 if r["y"] else -1.0


def st(rs, pts=0.0):
    n = len(rs)
    if not n:
        return None
    w = sum(r["y"] for r in rs)
    exp = sum(r["p_market"] if r.get("p_market") else 1 / r["dec"] for r in rs)       # the no-vig close's wins
    var = sum((r.get("p_market") or 1 / r["dec"]) * (1 - (r.get("p_market") or 1 / r["dec"])) for r in rs)
    net = sum(flat(r, pts) for r in rs)
    return dict(n=n, w=w, exp=exp, z=(w - exp) / math.sqrt(var) if var else 0.0, roi=100 * net / n, net=net)


def s(o, short=False):
    if not o:
        return "      -      " if short else "        -                       "
    if short:
        return f"{o['w']:4d}-{o['n'] - o['w']:<4d}{o['roi']:+6.1f}%"
    return f"{o['w']:4d}-{o['n'] - o['w']:<4d} exp {o['exp']:6.1f} z{o['z']:+5.2f} {o['roi']:+6.1f}%"


def line(name, rs, w=44, say=print):
    a = st(rs)
    if not a:
        say(f"  {name:{w}s} -")
        return None
    hs = {h: st([r for r in rs if r["half"] == h]) for h in ("train", "held", "now")}
    seas = defaultdict(float)
    for r in rs:
        seas[r["sea"]] += flat(r)
    w1 = st(rs, 1.0)
    say(f"  {name:{w}s} {s(a)} | train {s(hs['train'], 1)} | held {s(hs['held'], 1)} | NOW {s(hs['now'], 1)} | up {sum(v > 0 for v in seas.values())}/{len(seas)} | 1pt worse {w1['roi']:+6.1f}%")
    return dict(all=a, **hs)


def placebo(rs, pool, draws=2000, seed=1222, worse=False):
    """of 2,000 random same-size draws from `pool` matched on nothing but size, how many do as well (or as badly), flat"""
    n = len(rs)
    if n < 5 or len(pool) <= n:
        return None
    mine = sum(flat(r) for r in rs) / n
    fl = [flat(r) for r in pool]
    rnd = random.Random(seed)
    if worse:
        return sum(1 for _ in range(draws) if sum(rnd.sample(fl, n)) / n <= mine + 1e-9)
    return sum(1 for _ in range(draws) if sum(rnd.sample(fl, n)) / n >= mine - 1e-9)


def band(o):
    return "fav" if o < 100 else "+100..150" if o <= 150 else "+151..199" if o < 200 else "+200..350" if o <= 350 else "+351 up"
