"""12/17 - THE 2u DOGS - the shared rig.
R3 (dogs_1117/funnel6.py: the board TODAY's code builds, every board day at the closing price, every moneyline side with
its dog score, the score's parts and - college hoops - the dog read and its parts), the 11/30 rows (2023-10-01 ->
2026-11-29, ~/.cache/d503_dogs1117/rows) PLUS A NEW CHUNK built for this study on today's code: 2026-11-30 -> 2026-12-16
(~/.cache/d503_dogs1217/fE0.jsonl - the rows no earlier study could see).
Halves: TRAIN = to 2025-06-30, HELD = 2025-07-01 -> 2026-10-12, NOW = this season, 2026-10-13 -> 12/16 (the third look -
the season the owner is talking about). The dog score's weights were fit with train + held seen; NOW is the only
stretch nothing was fit on.
THE BAR: both halves, most seasons, a price-matched placebo under 5% (100 of 2,000), the worst stretch within x1.5, a
point worse than the close. ~20 studies were read on these rows - a single cell at z 2 is what 20 looks produce."""
import glob
import json
import math
import os
import random
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "dogs_1117"))
import dlib as D  # noqa: E402

NEW = os.path.expanduser("~/.cache/d503_dogs1217")
half, season, flat = D.half, D.season, D.flat


def load():
    rows = D.r3()
    seen = {(r["gid"], r["side"]) for r in rows}
    for q in sorted(glob.glob(NEW + "/fE*.jsonl")):
        for ln in open(q):
            if not ln.strip():
                continue
            r = json.loads(ln)
            if r.get("result") not in ("won", "lost") or (r["gid"], r["side"]) in seen:
                continue
            seen.add((r["gid"], r["side"]))
            r["x"] = r.get("x") or {}
            r["new"] = True
            rows.append(r)
    for r in rows:
        r["h"] = {"train": "train", "held": "held", "live": "now"}[half(r["date"])]
        r["nv"] = r["p_market"] if r.get("p_market") is not None else 1 / r["dec"]
        r["won"] = r["result"] == "won"
    return rows


def st(rs, pts=0.0):
    n = len(rs)
    if not n:
        return None
    w = sum(r["won"] for r in rs)
    ex = sum(r["nv"] for r in rs)
    var = sum(r["nv"] * (1 - r["nv"]) for r in rs)
    net = sum(flat(r, pts) for r in rs)
    return dict(n=n, w=w, ex=ex, z=(w - ex) / math.sqrt(var) if var else 0.0, roi=100 * net / n, net=net,
                over=100 * (w - ex) / n)          # over = points of win chance the cell ran over the no-vig close


def s(o):
    return f"{o['w']:4d}-{o['n'] - o['w']:<4d} {o['roi']:+6.1f}% ({o['over']:+5.1f})" if o else "     -                    "


def cell(name, rs, w=44, say=print):
    """all (train + held + now): record, flat ROI, wins against the no-vig close's count, z; then each stretch; seasons up;
    a point worse than the close. (+x.x) = points of win chance over the no-vig close."""
    a = st(rs)
    if not a:
        say(f"  {name:{w}s} -")
        return None
    t, h, n = (st([r for r in rs if r["h"] == k]) for k in ("train", "held", "now"))
    seas = defaultdict(float)
    for r in rs:
        seas[season(r["date"])] += flat(r)
    w1 = st(rs, 1.0)
    up = sum(v > 0 for v in seas.values())
    say(f"  {name:{w}s} {s(a)} won {a['w']} / close expects {a['ex']:6.1f} z {a['z']:+5.2f} | train {s(t)} | held {s(h)} | NOW {s(n)} | up {up}/{len(seas)} | 1pt worse {w1['roi']:+6.1f}%")
    return dict(all=a, train=t, held=h, now=n, up=up, ns=len(seas), w1=w1)


def pband(o):
    return 0 if o < 100 else 1 if o <= 125 else 2 if o <= 150 else 3 if o <= 199 else 4 if o <= 250 else 5


def placebo(rs, pool, draws=2000, seed=1217, lo=False):
    """PRICE-MATCHED: how many of 2,000 random draws from `pool` - the same count out of each price band (and league) -
    did as well (lo = as badly), flat ROI."""
    if len(rs) < 8:
        return None
    by = defaultdict(list)
    for r in pool:
        by[(r["league"], pband(r["odds"]))].append(flat(r))
    need = defaultdict(int)
    for r in rs:
        need[(r["league"], pband(r["odds"]))] += 1
    if any(len(by[k]) < v for k, v in need.items()):
        return None
    mine = sum(flat(r) for r in rs) / len(rs)
    rnd = random.Random(seed)
    c = 0
    for _ in range(draws):
        tot = sum(sum(rnd.sample(by[k], v)) for k, v in need.items()) / len(rs)
        c += (tot <= mine + 1e-9) if lo else (tot >= mine - 1e-9)
    return c


def worst(plays):
    """[(row, units)] -> the worst stretch in units, by day"""
    per = defaultdict(float)
    for r, u in plays:
        per[r["date"]] += u * flat(r)
    return D.worst(per)


def slot(R, cap=2, gate=4.0, road_gate=3.0):
    """the college hoops dog slot AS LIVE on a row set: a dog +100..+350, the dog read (the 11/14 home-dog -1 is in the
    row's read) at the gate (a TRUE road dog 3 - the 11/17 gate), both teams 4+ games, never a game the board is already
    on with another kind, the best two reads a night (a tie: the bigger efficiency gap). -> rows, each with r['su'] the
    size it would carry today (road dog at 3 ½u, read 4 1u, 5+ 2u)."""
    taken = {r["gid"] for r in R if r.get("kind") in ("lock", "play", "dogplay", "dog", "solo") and r["league"] == "ncaab"}
    by = defaultdict(list)
    for r in R:
        if r["league"] != "ncaab" or not 100 <= r["odds"] <= 350 or r.get("dog_read") is None:
            continue
        if not (r.get("read_parts") or {}).get("games_ok") or r["gid"] in taken:
            continue
        road = (not r["home"]) and not r.get("neutral")
        g = road_gate if (road and road_gate is not None) else gate
        if r["dog_read"] >= g:
            by[r["date"]].append(r)
    out = []
    for d, v in by.items():
        seen = set()
        for r in sorted(v, key=lambda r: (-r["dog_read"], -((r["x"].get("eff_p") or 0) - r["nv"]))):
            if r["gid"] not in seen and len(seen) < cap:
                seen.add(r["gid"])
                r["su"] = 0.5 if r["dog_read"] < 4 else 1.0 if r["dog_read"] < 5 else 2.0
                out.append(r)
    return sorted(out, key=lambda r: (r["date"], r["gid"]))
