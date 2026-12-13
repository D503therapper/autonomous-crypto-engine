"""12/13 daily studies - THE PRE-TIP LOG, READ AT ITS SIZE (data/sports/h1_lines.jsonl.gz - sports_h1log, hourly since
11/3: Action Network's consensus full-game spread / moneyline / total and 1st-half spread / total for every NBA and
college hoops game inside ~24 hours of its tip, with our own ESPN spread beside it).

The 11/11 spreads study read 252 college hoops games of it and said "keep logging (re-test at 1,000 games)"; yesterday's
run could not study the total's move ("our line tape holds moneylines and spreads, no totals") - this log holds totals.

S1  the 1st-half spread against 0.549 x the full spread (the 11/3 lead), on the last number 10+ minutes before the tip
S2  the 1st-half number that did not follow the full game's move
S3  THE TOTAL'S MOVE - first logged total to the last pre-tip one - with it and against it, at the last pre-tip number
S4  the 1st-half total against its usual share of the full total
S5  what the 1st-half TOTAL's share says about the full-game total (the 1H SPREAD's share of the full spread is the
    10/29 read, sports_leads.h1_share - not run again)
S6  our own ESPN spread against the consensus at the same hour - the side our number is kind to, at OUR number

No look-ahead: every bet is a number logged before the tip, graded on the game file's final / 1st-half score. One
season, six weeks - the halves are 11/3-11/22 and 11/23-12/12. Spread / total bets at the logged juice (-110 where the
log holds none; a 1st-half total at -115, what the 1H market charges).
python results/studies/daily_1213/s_h1.py > results/studies/daily_1213/s_h1_out.txt"""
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

SPLIT = "2026-11-23"
RATIO = {"ncaab": 0.549, "nba": 0.57}     # the 1H line's share of the full spread (11/3 fit; 11/11 S4 for the NBA)
CELLS = [0]


def t(s):
    return datetime.strptime(s[:16], "%Y-%m-%dT%H:%M")


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def dec(o):
    o = o or -110
    return 1 + (o / 100 if o > 0 else 100 / -o)


def load():
    games = {}
    for lg in ("nba", "ncaab"):
        games.update(sd.load_games(lg))
    by = defaultdict(list)
    for r in h1log.read():
        if r.get("g") and r.get("s") and r.get("t") and str(r.get("st") or "scheduled").lower() in ("scheduled", "", "none", "pre", "created"):
            if t(r["t"]) <= t(r["s"]) - timedelta(minutes=10):
                by[r["g"]].append(r)
    out = []
    for gid, rows in by.items():
        g = games.get(gid) or {}
        if g.get("status") != "final":
            continue
        hs, as_ = num(g.get("home_score")), num(g.get("away_score"))
        try:
            lh = [float(x) for x in str(g.get("ls_home") or "").split(",") if x != ""]
            la = [float(x) for x in str(g.get("ls_away") or "").split(",") if x != ""]
        except ValueError:
            lh = la = []
        if hs is None or as_ is None:
            continue
        n1 = 1 if g["league"] == "ncaab" else 2
        h1 = (sum(lh[:n1]), sum(la[:n1])) if len(lh) >= n1 + 1 and len(la) >= n1 + 1 else None
        rows.sort(key=lambda r: r["t"])
        out.append({"g": gid, "lg": g["league"], "day": g["start"][:10], "hs": hs, "as": as_, "h1": h1, "rows": rows,
                    "first": rows[0], "last": rows[-1], "close_sp": num(g.get("spread_home")), "close_tot": num(g.get("total"))})
    return out


def cell(name, bets):
    """bets: [(day, won, american)] - pushes already dropped. Cover %, ROI, z against a coin, the two halves."""
    CELLS[0] += 1
    n = len(bets)
    if not n:
        print(f"  {name:<78} -")
        return None

    def one(bs):
        m = len(bs)
        if not m:
            return "    -    "
        w = sum(b[1] for b in bs)
        pr = sum((dec(b[2]) - 1) if b[1] else -1 for b in bs)
        return f"{w}-{m - w} {w / m * 100:.1f}% {pr / m * 100:+.1f}%"
    w = sum(b[1] for b in bets)
    z = (w - n / 2) / math.sqrt(n / 4)
    a, b = [x for x in bets if x[0] < SPLIT], [x for x in bets if x[0] >= SPLIT]
    print(f"  {name:<78} {one(bets):<24} z {z:+.2f} | 11/3-11/22 {one(a):<22} | 11/23-12/12 {one(b)}")
    return z


def sp_bet(home, margin, line, juice):
    """(won, juice) of a spread bet on the home / away side with the home line; None on a push."""
    r = margin + line
    if r == 0:
        return None
    return ((r > 0) == home, juice or -110)


def spo(d, i):
    try:
        return d["spo"][i]
    except (KeyError, TypeError, IndexError):
        return -110


def main():
    G = load()
    for lg in ("ncaab", "nba"):
        gs = [g for g in G if g["lg"] == lg]
        print(f"\n===== {lg}: {len(gs)} finished games with a pre-tip row ({min(g['day'] for g in gs)} .. {max(g['day'] for g in gs)}); "
              f"with a 1H score {sum(1 for g in gs if g['h1'])}; rows a game {sum(len(g['rows']) for g in gs) / len(gs):.1f}")
        k = RATIO[lg]
        # ---- S1
        print(f"S1 the 1H spread against {k} x the full spread, the last pre-tip number, at the 1H's own juice")
        for th in (0.5, 0.75, 1.0, 1.5):
            bets = []
            for g in gs:
                L = g["last"]
                f, h = (L.get("fg") or {}), (L.get("h1") or {})
                if g["h1"] is None or f.get("sp") is None or h.get("sp") is None:
                    continue
                gap = h["sp"] - k * f["sp"]                 # + = the home side gets more 1H points than the full line says
                if abs(gap) < th:
                    continue
                home = gap > 0
                b = sp_bet(home, g["h1"][0] - g["h1"][1], h["sp"], spo(h, 0 if home else 1))
                if b:
                    bets.append((g["day"], b[0], b[1]))
            cell(f"the side the 1H line leaves {th}+ cheap", bets)
        base = []
        for g in gs:
            h = (g["last"].get("h1") or {})
            if g["h1"] is None or h.get("sp") is None:
                continue
            for home in (True, False):
                b = sp_bet(home, g["h1"][0] - g["h1"][1], h["sp"], spo(h, 0 if home else 1))
                if b:
                    base.append((g["day"], b[0], b[1]))
        cell("(the base: every 1H side at its juice)", base)
        CELLS[0] -= 1
        # ---- S2
        print("S2 the full spread moved from its first logged number and the 1H number did not follow")
        for mv in (1.0, 1.5):
            bets = []
            for g in gs:
                F, L = g["first"], g["last"]
                try:
                    dfg = L["fg"]["sp"] - F["fg"]["sp"]
                    dh1 = L["h1"]["sp"] - F["h1"]["sp"]
                except (KeyError, TypeError):
                    continue
                if g["h1"] is None or abs(dfg) < mv or abs(dh1 - k * dfg) < 0.5 or (dh1 - k * dfg) * dfg > 0:
                    continue
                home = dfg < 0                              # the full line moved toward the home side
                b = sp_bet(home, g["h1"][0] - g["h1"][1], L["h1"]["sp"], spo(L["h1"], 0 if home else 1))
                if b:
                    bets.append((g["day"], b[0], b[1]))
            cell(f"the full line moved {mv}+, the 1H half a point short of following: the 1H side it moved to", bets)
        # ---- S3
        print("S3 THE TOTAL'S MOVE (first logged total -> the last pre-tip one), the bet at the last pre-tip total, -110")
        for lo, hi in ((1.5, 3), (3, 99)):
            for up in (True, False):
                bets = []
                for g in gs:
                    try:
                        t0, t1 = g["first"]["fg"]["tot"], g["last"]["fg"]["tot"]
                    except (KeyError, TypeError):
                        continue
                    if t0 is None or t1 is None or g["first"]["t"] == g["last"]["t"]:
                        continue
                    d = t1 - t0
                    if not (lo <= (d if up else -d) < hi):
                        continue
                    pts = g["hs"] + g["as"]
                    if pts == t1:
                        continue
                    bets.append((g["day"], (pts > t1) == up, -110))
                cell(f"the total moved {'UP' if up else 'DOWN'} {lo}{'+' if hi > 50 else '-' + str(hi)}: WITH the move ({'over' if up else 'under'})", bets)
        bets = []
        for g in gs:
            try:
                t1 = g["last"]["fg"]["tot"]
            except (KeyError, TypeError):
                continue
            if t1 is not None and g["hs"] + g["as"] != t1:
                bets.append((g["day"], g["hs"] + g["as"] > t1, -110))
        cell("(the base: every over at the last pre-tip total)", bets)
        CELLS[0] -= 1
        # ---- S4
        sh = sorted(g["last"]["h1"]["tot"] / g["last"]["fg"]["tot"] for g in gs
                    if (g["last"].get("h1") or {}).get("tot") and (g["last"].get("fg") or {}).get("tot") and g["day"] < SPLIT)
        if sh:
            ks = sh[len(sh) // 2]
            print(f"S4 the 1H total against its usual share of the full total (the median share 11/3-11/22: {ks:.4f}), -115")
            for th in (1.0, 2.0):
                for over in (True, False):
                    bets = []
                    for g in gs:
                        f, h = (g["last"].get("fg") or {}), (g["last"].get("h1") or {})
                        if g["h1"] is None or not f.get("tot") or not h.get("tot"):
                            continue
                        gap = h["tot"] - ks * f["tot"]
                        if (gap <= -th) != over or abs(gap) < th:
                            continue
                        pts = g["h1"][0] + g["h1"][1]
                        if pts != h["tot"]:
                            bets.append((g["day"], (pts > h["tot"]) == over, -115))
                    cell(f"the 1H total {th}+ {'LOW' if over else 'HIGH'} for the full total: the 1H {'over' if over else 'under'}", bets)
        # ---- S5
        print("S5 what the 1H TOTAL says about the FULL game (the 1H spread's share is the 10/29 read - not run again)")
        rs = []
        for g in gs:
            f, h = (g["last"].get("fg") or {}), (g["last"].get("h1") or {})
            if f.get("tot") and h.get("tot") and g["hs"] + g["as"] != f["tot"]:
                rs.append((h["tot"] / f["tot"], g, f))
        rs.sort(key=lambda x: x[0])
        for nm, part in (("FRONT-LOADED total (the top fifth of the 1H total's share)", rs[-len(rs) // 5:] if rs else []),
                         ("BACK-LOADED total (the bottom fifth)", rs[:len(rs) // 5])):
            cell(f"{nm}: the full-game over", [(g["day"], g["hs"] + g["as"] > f["tot"], -110) for _, g, f in part])
        # ---- S6
        print("S6 our own ESPN spread against the consensus at the same hour (the last pre-tip row): the side OUR number is kind to, at our number, -110")
        moved = [0, 0, 0]
        for th in (0.5, 1.0, 1.5):
            bets, late, early = [], [], []
            for g in gs:
                L = g["last"]
                f = L.get("fg") or {}
                e = num(L.get("esp"))
                if e is None or f.get("sp") is None:
                    continue
                d = e - f["sp"]                             # + = ESPN gives the home side more points than the consensus
                if abs(d) < th:
                    continue
                home = d > 0
                b = sp_bet(home, g["hs"] - g["as"], e, -110)
                if b:
                    bets.append((g["day"], b[0], b[1]))
                    hrs = (t(g["rows"][-1]["s"]) - t(L["t"])).total_seconds() / 3600
                    (late if hrs <= 2 else early).append((g["day"], b[0], b[1]))
                if th == 0.5 and g["close_sp"] is not None:
                    moved[0] += 1
                    moved[1] += abs(g["close_sp"] - f["sp"]) < abs(g["close_sp"] - e)
                    moved[2] += abs(g["close_sp"] - f["sp"]) > abs(g["close_sp"] - e)
            cell(f"ESPN's number {th}+ off the consensus: the side it is kind to", bets)
            if th == 0.5:
                cell("   ... the last row inside 2 hours of the tip", late)
                cell("   ... the last row 2+ hours out", early)
        print(f"     where they differ by 0.5+: ESPN's own close ended nearer the consensus {moved[1]} of {moved[0]}, nearer ESPN's number {moved[2]}")
        # how often, how big
        ds = [abs(num(g["last"].get("esp")) - g["last"]["fg"]["sp"]) for g in gs
              if num(g["last"].get("esp")) is not None and (g["last"].get("fg") or {}).get("sp") is not None]
        if ds:
            print(f"     games with both numbers {len(ds)}: the same {sum(d == 0 for d in ds)}, 0.5 apart {sum(d == 0.5 for d in ds)}, 1.0 {sum(d == 1 for d in ds)}, 1.5+ {sum(d >= 1.5 for d in ds)}")
    n = CELLS[0]
    # the family bar: two-sided 5% over every cell read
    lo, hi = 0.0, 6.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if math.erfc(mid / math.sqrt(2)) > 0.05 / n:
            lo = mid
        else:
            hi = mid
    print(f"\ncells read: {n} - the family bar |z| {lo:.2f}")
    random.seed(1)


if __name__ == "__main__":
    main()
