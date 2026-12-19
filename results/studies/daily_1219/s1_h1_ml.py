"""12/19 daily studies - S1 / S2: THE HOURLY PRE-TIP LOG, the two re-reads that were dated for today.

S1  THE FIRST-HALF MONEYLINE'S LEAN, ON A PRICE A BETTOR COULD GET (the 11/28 read: the college hoops dog the book's
    first-half moneyline likes MORE than its full-game price says -1.7% on 5,403, the rest -11.1% on 6,904 - "real, not
    bettable at 8 AM: the book hangs the 1H price near the tip; read the tape 12/19"). The hourly log
    (data/sports/h1_lines.jsonl.gz, Action Network's consensus, 11/3 on) holds the 1st-half moneyline by the hour:
      (a) WHEN is it up - at the 8 AM PT board, 6 / 3 / 1 hours and 35 minutes before the tip
      (b) the 11/28 split on this season's dogs, the lean and the full-game price read off the SAME logged row, at
          the 8 AM board row and at the last row 35+ minutes before the tip; the cut = the 11/28 table
          (daily_1128/s1b_ncaab_cuts.json - the 60% point inside each 25-cent price bin and floor), the slope the
          11/28 one (0.678) and, beside it, one re-fit on this log's first half
S2  THE 1ST-HALF TOTAL A POINT HIGH FOR THE FULL TOTAL (12/13 S4: the 1H under 68-43, "read again at 300 such games"):
    the count today, the same cut (the median share fixed on 12/13: 0.473 college), the rows since 12/13 apart.

No look-ahead: every number is a row logged before the tip; the dog is graded on the final at the full-game moneyline
of that same row. One season. Halves: 11/3-11/25 / 11/26-12/18.
python results/studies/daily_1219/s1_h1_ml.py > results/studies/daily_1219/s1_h1_ml_out.txt"""
import json
import math
import os
import random
import sys
from collections import defaultdict
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402
import sports_h1log as h1log  # noqa: E402

SPLIT = "2026-11-26"
K1128 = 0.678
CUTS = json.load(open(os.path.join(os.path.dirname(HERE), "daily_1128", "s1b_ncaab_cuts.json")))
SHARE_1213 = {"ncaab": 0.473, "nba": 0.512}


def t(s):
    return datetime.strptime(s[:16], "%Y-%m-%dT%H:%M")


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def dec(o):
    return 1 + (o / 100 if o > 0 else 100 / -o)


def nv(h, a):
    ph, pa = 1 / dec(h), 1 / dec(a)
    return ph / (ph + pa)


def logit(p):
    return math.log(p / (1 - p))


def ml(d):
    try:
        a, b = d["ml"]
        if a and b and abs(a) >= 100 and abs(b) >= 100:
            return float(a), float(b)
    except (KeyError, TypeError, ValueError):
        pass
    return None


def load():
    games = {}
    for lg in ("nba", "ncaab"):
        games.update(sd.load_games(lg))
    by = defaultdict(list)
    for r in h1log.read():
        if r.get("g") and r.get("s") and r.get("t") and str(r.get("st") or "scheduled").lower() in ("scheduled", "", "none", "pre", "created"):
            if t(r["t"]) < t(r["s"]):
                by[r["g"]].append(r)
    out = []
    for gid, rows in by.items():
        g = games.get(gid) or {}
        hs, as_ = num(g.get("home_score")), num(g.get("away_score"))
        if g.get("status") != "final" or hs is None or as_ is None or str(g.get("stype") or "2") != "2":
            continue
        try:
            lh = [float(x) for x in str(g.get("ls_home") or "").split(",") if x != ""]
            la = [float(x) for x in str(g.get("ls_away") or "").split(",") if x != ""]
        except ValueError:
            lh = la = []
        n1 = 1 if g["league"] == "ncaab" else 2
        h1 = (sum(lh[:n1]), sum(la[:n1])) if len(lh) >= n1 + 1 and len(la) >= n1 + 1 else None
        rows.sort(key=lambda r: r["t"])
        out.append({"g": gid, "lg": g["league"], "day": g["start"][:10], "start": g["start"], "hs": hs, "as": as_, "h1": h1,
                    "rows": rows, "neutral": str(g.get("neutral")) == "1"})
    return out


def row_at(g, mins=None, board=False):
    """The last logged row `mins`+ minutes before the tip - or, board=True, the last row at / before the 8 AM PT board
    (16:00 UTC of the game's Pacific day; a game that tips before the board has none)."""
    s = t(g["start"])
    if board:
        pac = s - timedelta(hours=8)
        b = datetime(pac.year, pac.month, pac.day, 16, 10)          # (the board run logs at :00-:10)
        if b >= s - timedelta(minutes=35):
            return None
        ok = [r for r in g["rows"] if t(r["t"]) <= b and t(r["t"]) >= b - timedelta(hours=2)]
    else:
        ok = [r for r in g["rows"] if t(r["t"]) <= s - timedelta(minutes=mins)]
    return ok[-1] if ok else None


def one(bs):
    n = len(bs)
    if not n:
        return "    -"
    w = sum(b["won"] for b in bs)
    ex = sum(b["p"] for b in bs)
    var = sum(b["p"] * (1 - b["p"]) for b in bs) or 1
    roi = sum((dec(b["o"]) - 1) if b["won"] else -1 for b in bs) / n
    return f"{w} of {n} against {ex:.1f} (z {(w - ex) / math.sqrt(var):+.2f}) flat {roi * 100:+.1f}%"


def cell(name, bs, pool=None, seed=7):
    a, b = [x for x in bs if x["day"] < SPLIT], [x for x in bs if x["day"] >= SPLIT]
    s = f"  {name:<66} {one(bs):<48} | 11/3-11/25 {one(a):<46} | 11/26-12/18 {one(b)}"
    if pool and len(bs) >= 30:
        rnd, n = random.Random(seed), 0
        mine = sum(x["won"] - x["p"] for x in bs) / len(bs)
        bins = defaultdict(list)
        for x in pool:
            bins[int(x["o"] // 25)].append(x)
        need = defaultdict(int)
        for x in bs:
            need[int(x["o"] // 25)] += 1
        for _ in range(2000):
            tot = 0.0
            for k_, m in need.items():
                for x in rnd.sample(bins[k_], m):
                    tot += x["won"] - x["p"]
            n += (tot / len(bs)) >= mine
        s += f" | a price-matched set as good {n} of 2,000"
    print(s)


def dogs_at(gs, k, **kw):
    out = []
    for g in gs:
        r = row_at(g, **kw)
        if not r:
            continue
        f, h = ml(r.get("fg") or {}), ml(r.get("h1") or {})
        if not f:
            continue
        pf = nv(*f)
        for side in ("home", "away"):
            o = f[0] if side == "home" else f[1]
            if not 100 <= o <= 350:
                continue
            won = (g["hs"] > g["as"]) == (side == "home")
            d = {"day": g["day"], "o": o, "won": won, "p": pf if side == "home" else 1 - pf, "lean": None,
                 "w": "neutral" if g["neutral"] else ("home" if side == "home" else "road")}
            if h:
                lean = logit(nv(*h)) - k * logit(pf)
                d["lean"] = lean if side == "home" else -lean
                c = CUTS.get(f"{int(o // 25)}|{d['w']}")
                d["hi"] = None if c is None else d["lean"] > c
            out.append(d)
    return out


def main():
    G = load()
    for lg in ("ncaab", "nba"):
        gs = [g for g in G if g["lg"] == lg]
        print(f"\n===== {lg}: {len(gs)} finished regular-season games on the log ({min(g['day'] for g in gs)} .. {max(g['day'] for g in gs)})")
        # ---- (a) when is the 1st-half moneyline up
        print("S1a WHEN THE 1ST-HALF MONEYLINE IS UP (the share of games whose logged row at that time carries it; of the games with a full-game moneyline on that row)")
        for name, kw in (("at the 8 AM PT board", dict(board=True)), ("6 hours before the tip", dict(mins=360)),
                         ("3 hours before", dict(mins=180)), ("1 hour before", dict(mins=60)), ("35 minutes before", dict(mins=35)),
                         ("the last row before the tip", dict(mins=0))):
            have = [(g, row_at(g, **kw)) for g in gs]
            have = [(g, r) for g, r in have if r and ml(r.get("fg") or {})]
            up = sum(1 for g, r in have if ml(r.get("h1") or {}))
            print(f"  {name:<32} {up} of {len(have)} ({100 * up / max(1, len(have)):.0f}%)")
        if lg != "ncaab":
            continue
        # ---- (b) the split
        rows = [(logit(nv(*ml(r["fg"]))), logit(nv(*ml(r["h1"])))) for g in gs if g["day"] < SPLIT
                for r in [row_at(g, mins=35)] if r and ml(r.get("fg") or {}) and ml(r.get("h1") or {})]
        k_fit = sum(a * b for a, b in rows) / sum(a * a for a, _ in rows)
        print(f"S1b THE 11/28 SPLIT ON THIS SEASON'S DOGS +100..+350 (the slope: 11/28's {K1128}; this log's first half re-fit {k_fit:.3f} on {len(rows)} games)")
        for name, kw in (("the 8 AM PT board row", dict(board=True)), ("the last row 3+ hours before the tip", dict(mins=180)),
                         ("the last row 35+ minutes before the tip", dict(mins=35))):
            for kname, k in (("11/28 slope", K1128), ("re-fit slope", k_fit)):
                ds = dogs_at(gs, k, **kw)
                withp = [d for d in ds if d["lean"] is not None and d.get("hi") is not None]
                print(f" -- {name}, {kname}: {len(ds)} dogs, {len(withp)} with a first-half price and a cut")
                cell("every dog on the row", ds)
                cell("every dog with a first-half price", withp)
                cell("the first half likes it MORE (over the 11/28 cut)", [d for d in withp if d["hi"]], withp)
                cell("the first half likes it LESS (the rest)", [d for d in withp if not d["hi"]])
                if kname == "11/28 slope":
                    for w in ("home", "road", "neutral"):
                        cell(f"   likes it more, {w}", [d for d in withp if d["hi"] and d["w"] == w])
                        cell(f"   likes it less, {w}", [d for d in withp if not d["hi"] and d["w"] == w])
                    for lo, hi in ((100, 150), (151, 250), (251, 350)):
                        cell(f"   likes it more, +{lo}..+{hi}", [d for d in withp if d["hi"] and lo <= d["o"] <= hi])
                        cell(f"   likes it less, +{lo}..+{hi}", [d for d in withp if not d["hi"] and lo <= d["o"] <= hi])
                    # this log's own thirds (no 11/28 cut): the lean's top / bottom third inside home / road / neutral
                    for w in ("home", "road"):
                        v = sorted(d["lean"] for d in withp if d["w"] == w)
                        if len(v) >= 60:
                            lo_, hi_ = v[len(v) // 3], v[2 * len(v) // 3]
                            cell(f"   this log's top third of the lean, {w}", [d for d in withp if d["w"] == w and d["lean"] > hi_])
                            cell(f"   this log's bottom third of the lean, {w}", [d for d in withp if d["w"] == w and d["lean"] <= lo_])
    # ---- S2
    print("\nS2 THE 1ST-HALF TOTAL A POINT HIGH FOR THE FULL TOTAL (the 12/13 cut: the 1H total 1+ over its usual share of the full total; the 1H under at -115)")
    for lg in ("ncaab", "nba"):
        k = SHARE_1213[lg]
        for name, sign in (("a point HIGH -> the 1H under", 1), ("a point LOW -> the 1H over", -1)):
            for part, lo, hi in (("all", "2026-11-03", "2099"), ("11/3-12/12 (the 12/13 read)", "2026-11-03", "2026-12-13"), ("12/13 on (new)", "2026-12-13", "2099")):
                w = n = 0
                for g in G:
                    if g["lg"] != lg or g["h1"] is None or not lo <= g["day"] < hi:
                        continue
                    ok = [r for r in g["rows"] if t(r["t"]) <= t(g["start"]) - timedelta(minutes=10)]
                    if not ok:
                        continue
                    f, h = ok[-1].get("fg") or {}, ok[-1].get("h1") or {}
                    if f.get("tot") is None or h.get("tot") is None:
                        continue
                    gap = h["tot"] - k * f["tot"]
                    if sign * gap < 1:
                        continue
                    pts = sum(g["h1"])
                    if pts == h["tot"]:
                        continue
                    n += 1
                    w += (pts < h["tot"]) if sign > 0 else (pts > h["tot"])
                roi = (w * (100 / 115) - (n - w)) / n * 100 if n else 0
                z = (w - n / 2) / math.sqrt(n / 4) if n else 0
                print(f"  {lg} {name:<30} {part:<28} {w}-{n - w} ({100 * w / max(1, n):.1f}%) {roi:+.1f}% z {z:+.2f}")


if __name__ == "__main__":
    main()
