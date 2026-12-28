"""12/28 THE DEEP REBUILD - the shared loader for the one-league replay rows (rig.py -> ~/.cache/d503_rebuild1228/rows).
Seasons run July 1 -> June 30. For HOCKEY: OLD = 2018-19 .. 2022-23 (five seasons no rig had ever replayed - the dog
score's weights were studied on closes that include them, but the SCORE, its gate and its sizes were only ever tested
on 2023-26), MID = 2023-24 / 2024-25, HELD = 2025-26, NOW = this season."""
import glob, json, math, os, random
from collections import defaultdict

ROWS = os.path.expanduser("~/.cache/d503_rebuild1228/rows")


def season(d):
    y = int(d[:4])
    return y if d[5:] >= "07-01" else y - 1


def era(d):
    s = season(d)
    return "old" if s <= 2022 else "mid" if s <= 2024 else "held" if s == 2025 else "now"


def load(prefix):
    out, seen = [], set()
    for f in sorted(glob.glob(f"{ROWS}/{prefix}*.jsonl")):
        for l in open(f):
            try:
                r = json.loads(l)
            except ValueError:
                continue
            if r.get("result") not in ("won", "lost"):
                continue
            k = (r["gid"], r["side"], r["market"])
            if k in seen:
                continue
            seen.add(k)
            r["y"] = 1 if r["result"] == "won" else 0
            r["sea"], r["era"] = season(r["date"]), era(r["date"])
            out.append(r)
    return out


def pm(r):
    return r.get("p_market") or 1 / r["dec"]


def flat(r, pts=0.0, dec=None):
    """net at 1u at the closing price (or `dec`); pts = points of win chance worse than that price"""
    dec = dec or r["dec"]
    if pts:
        dec = 1 / min(0.97, 1 / dec + pts / 100)
    return dec - 1 if r["y"] else -1.0


def st(rs, pts=0.0, key=None):
    n = len(rs)
    if not n:
        return None
    w = sum(r["y"] for r in rs)
    exp = sum(pm(r) for r in rs)
    var = sum(pm(r) * (1 - pm(r)) for r in rs)
    net = sum(flat(r, pts, r.get(key) if key else None) for r in rs)
    return dict(n=n, w=w, exp=exp, z=(w - exp) / math.sqrt(var) if var else 0.0, roi=100 * net / n, net=net)


def s(o):
    if not o:
        return "        -                        "
    return f"{o['w']:4d}-{o['n'] - o['w']:<4d} exp {o['exp']:6.1f} z{o['z']:+5.2f} {o['roi']:+6.1f}%"


def line(name, rs, w=46, say=print, eras=("old", "mid", "held", "now")):
    a = st(rs)
    if not a:
        say(f"  {name:{w}s} -")
        return None
    seas = defaultdict(list)
    for r in rs:
        seas[r["sea"]].append(r)
    up = sum(1 for v in seas.values() if sum(flat(r) for r in v) > 0)
    b = st(rs, 1.0)
    es = "  ".join(f"{e} {st([r for r in rs if r['era'] == e])['roi']:+6.1f}% n{len([r for r in rs if r['era'] == e]):<4d}"
                   if any(r["era"] == e for r in rs) else f"{e}    -        " for e in eras)
    say(f"  {name:{w}s} {s(a)} | {es} | seas {up}/{len(seas)} | 1pt worse {b['roi']:+5.1f}%")
    return a


def slope(rs, gap):
    """b of (won - close) on (read - close): 1 = the gap is all true. -> (b, z, n)"""
    xs = [(gap(r), r["y"] - pm(r), pm(r)) for r in rs if gap(r) is not None]
    sxx = sum(x * x for x, _, _ in xs)
    if not sxx:
        return 0.0, 0.0, len(xs)
    b = sum(x * e for x, e, _ in xs) / sxx
    se = math.sqrt(sum(x * x * p * (1 - p) for x, _, p in xs)) / sxx
    return b, b / se if se else 0.0, len(xs)


def placebo(rs, pool, n=2000, seed=7):
    """how many of n random same-size draws from pool have a net at least rs's"""
    if not rs or len(pool) < len(rs):
        return None
    rnd = random.Random(seed)
    tgt = sum(flat(r) for r in rs)
    k = len(rs)
    return sum(1 for _ in range(n) if sum(flat(r) for r in rnd.sample(pool, k)) >= tgt)


def worst(seq):
    """deepest peak-to-trough of a cumulative unit path"""
    peak = cur = dd = 0.0
    for x in seq:
        cur += x
        peak = max(peak, cur)
        dd = min(dd, cur - peak)
    return dd


# ---------------------------------------------------------------- the EARLY price (what the 8 AM board really bets)
def _dec(o):
    o = float(o)
    return 1 + o / 100 if o > 0 else 1 + 100 / -o


_PAID = None


def _paid():
    """the paid 8 AM look (data/sports/odds_history/icehockey_nhl.jsonl.gz, 1/2021 - 4/2023, already on disk - nothing
    pulled): {(game day UTC, home nickname-ending name, away ...): (home american, away american)} at DraftKings, else
    the median book. One snapshot a game: the LAST one taken before the game's own day ends (the morning of the game)."""
    global _PAID
    if _PAID is not None:
        return _PAID
    import gzip, statistics
    _PAID = {}
    repo = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    with gzip.open(os.path.join(repo, "data/sports/odds_history/icehockey_nhl.jsonl.gz"), "rt") as f:
        for l in f:
            r = json.loads(l)
            if "snap" not in r or not r.get("b"):
                continue
            if r["snap"] >= r["t"] or r["t"][:10] > r["snap"][:10] and (r["t"][11:13] > "08" or r["t"][:10] > _next(r["snap"][:10])):
                continue                    # (only the morning-of snapshot: the game starts within ~17 hours of it)
            b = r["b"].get("draftkings")
            if not b:
                hs = [v[0] for v in r["b"].values() if v and v[0] is not None]
                as_ = [v[1] for v in r["b"].values() if v and v[1] is not None]
                if not hs or not as_:
                    continue
                b = [statistics.median(hs), statistics.median(as_)]
            _PAID[(r["t"][:13], r["h"].lower(), r["a"].lower())] = (b[0], b[1], r["snap"])
    return _PAID


def _next(d):
    from datetime import date, timedelta
    y, m, dd = map(int, d.split("-"))
    return (date(y, m, dd) + timedelta(days=1)).isoformat()


def early_dec(r):
    """the decimal price of this side at the EARLY look: ESPN's open (2023-24 on, on the row) or the paid 8 AM look
    (2021-23). None = no early price on file."""
    ho, ao = r.get("ml_home_open"), r.get("ml_away_open")
    if ho not in (None, "") and ao not in (None, ""):
        try:
            return _dec(ho if r["side"] == "home" else ao)
        except ValueError:
            return None
    st_ = (r.get("start") or "")[:13]
    if not st_:
        return None
    me, op = (r.get("team") or "").lower(), (r.get("opp") or "").lower()
    hn, an = (me, op) if r["side"] == "home" else (op, me)
    for (t, h, a), v in _paid_by_hour().get(st_, ()):
        if h.endswith(hn) and a.endswith(an):
            try:
                return _dec(v[0] if r["side"] == "home" else v[1])
            except (TypeError, ValueError):
                return None
    return None


_BYH = None


def _paid_by_hour():
    global _BYH
    if _BYH is None:
        _BYH = defaultdict(list)
        for k, v in _paid().items():
            _BYH[k[0]].append((k, v))
    return _BYH
