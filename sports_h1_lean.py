"""🕐 THE FIRST-HALF MONEYLINE'S LEAN (12/19 daily studies S1 - a TRACKER LEAD: a stamp, never a read, a pick or a size).

The 11/28 read (results/studies/daily_1128/ S1): take the book's first-half moneyline and its full-game moneyline on
the same game, no-vig both, in log-odds; the first half runs at 0.678 x the full game in college hoops; what is left
is the LEAN - plus = the book's first half likes this side more than its own full-game price says. The college hoops
dog +100..+350 whose lean sat in the top two fifths of its 25-cent price bin and floor: -1.7% on 5,403; the rest
-11.1% on 6,904 (train -3.7% / -13.0%, held +0.8% / -7.8%, a price-matched placebo 0 of 2,000 each way). It was "real,
not bettable at 8 AM" - ESPN's game file only shows the first-half price near the tip.

12/19 (results/studies/daily_1219/s1_h1_ml.py - the hourly pre-tip log, data/sports/h1_lines.jsonl.gz, Action
Network's consensus since 11/3): THE PRICE IS UP AT THE 8 AM BOARD on 1,167 of 1,341 college hoops games (87%; 91%
three hours before the tip). On this season's 544 dogs with a first-half price on the board row the 11/28 cut reads
the same way and proves nothing yet: likes it MORE 50 of 138 against 46.6 expected (+4.2%), the rest 155 of 406
against 147.8 (-1.0%); three hours before the tip 60 of 157 against 53.3 (+9.0%) / 157 of 432 against 157.1 (-5.6%).
So it goes on the tracker at the board's own hour, both sides of the cut, and the board never reads it.

CUTS: the 11/28 table (daily_1128/s1b_ncaab_cuts.json) - the 60% point of the lean inside each 25-cent price bin
(odds // 25) and floor, cut on the 2021-23 seasons."""
import math
import os

import sports_h1log

K = 0.678                 # first-half log-odds = K x the full game's (college hoops, the 11/28 train seasons)
FRESH_H = 3               # a logged row older than this (against the log's newest row) is not "now"
CUTS = {"4|home": 0.0151, "4|neutral": 0.0033, "4|road": -0.0109, "5|home": 0.0244, "5|neutral": -0.0001, "5|road": -0.0118,
        "6|home": 0.0248, "6|neutral": -0.0023, "6|road": -0.0255, "7|home": 0.0329, "7|neutral": -0.0007, "7|road": -0.0289,
        "8|home": 0.0146, "8|neutral": -0.0229, "8|road": -0.0237, "9|home": 0.0054, "9|neutral": -0.0109, "9|road": -0.0142,
        "10|home": 0.0029, "10|road": -0.0158, "11|home": 0.0003, "11|neutral": -0.0067, "11|road": -0.0101,
        "12|home": 0.0048, "12|road": 0.001, "13|home": 0.0314, "13|road": -0.0144, "14|road": -0.0009}
_CACHE = {}


def _dec(o):
    return 1 + (o / 100 if o > 0 else 100 / -o)


def _nv(h, a):
    ph, pa = 1 / _dec(h), 1 / _dec(a)
    return ph / (ph + pa)


def _ml(d):
    try:
        a, b = (d or {})["ml"]
        if a and b and abs(a) >= 100 and abs(b) >= 100:
            return float(a), float(b)
    except (KeyError, TypeError, ValueError):
        pass
    return None


def lean(row, side):
    """The lean of `side` ("home" / "away") on one logged row: its first-half log-odds minus K x its full-game
    log-odds. None when the row lacks either moneyline."""
    f, h = _ml((row or {}).get("fg")), _ml((row or {}).get("h1"))
    if not f or not h or side not in ("home", "away"):
        return None
    pf, ph = _nv(*f), _nv(*h)
    x = math.log(ph / (1 - ph)) - K * math.log(pf / (1 - pf))
    return x if side == "home" else -x


def likes(row, side, neutral=False):
    """Does the first half like this DOG more than its full-game price says (over the 11/28 cut for its price bin and
    floor)? True / False; None = unread (no first-half price, not a dog +100..+350 on the row, a bin with no cut)."""
    f = _ml((row or {}).get("fg"))
    x = lean(row, side)
    if f is None or x is None:
        return None
    o = f[0] if side == "home" else f[1]
    if not 100 <= o <= 350:
        return None
    cut = CUTS.get(f"{int(o // 25)}|{'neutral' if neutral else 'home' if side == 'home' else 'road'}")
    return None if cut is None else x > cut


def latest(path=None):
    """{our game id: its newest pre-tip row} off the hourly log - only rows inside FRESH_H hours of the log's newest
    row (a quiet source says nothing). Cached on the file's size."""
    p = path or sports_h1log.PATH
    try:
        key = (p, os.path.getsize(p))
    except OSError:
        return {}
    if _CACHE.get("key") != key:
        rows = [r for r in sports_h1log.read(p) if r.get("g") and r.get("t") and r.get("s")]
        out = {}
        if rows:
            new = max(r["t"] for r in rows)
            from datetime import datetime, timedelta
            lo = (datetime.strptime(new[:16], "%Y-%m-%dT%H:%M") - timedelta(hours=FRESH_H)).strftime("%Y-%m-%dT%H:%MZ")
            for r in rows:
                if r["t"] >= lo and r["t"] < r["s"] and str(r.get("st") or "scheduled").lower() not in sports_h1log.LIVE_ST:
                    if r["g"] not in out or r["t"] > out[r["g"]]["t"]:
                        out[r["g"]] = r
        _CACHE.clear()
        _CACHE.update(key=key, rows=out)
    return _CACHE["rows"]
