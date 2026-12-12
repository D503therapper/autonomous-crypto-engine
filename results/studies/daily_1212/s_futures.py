"""12/12 daily studies - S1 / S2: THE FUTURES BOARD AGAINST THE GAME PRICE. sports_futures has logged every title /
conference market once a day since 10/2 (data/sports/futures/) - "could not be run" on 11/14 (too few days). 72 days
now. One season only: the halves are by date (before / from 11/10), wins are read against the no-vig close, and
ESPN's open is the second price.
  S1 THE MOVE: a team whose conference-winner price shortened / lengthened the most over the last 7 days (the top /
     bottom fifth of its league that day, log-odds change of the no-vig share) - the market marking it up or down.
  S2 THE LEVEL: the dog the futures board rates ABOVE tonight's favorite (its no-vig conference share is higher,
     conferences apart - the share inside its own conference), and by 1.5x+.
python results/studies/daily_1212/s_futures.py"""
import glob
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib  # noqa: E402

CONF = {"nba": ("Eastern Conference - Winner", "Western Conference - Winner"),
        "nhl": ("Eastern Conference - Winner", "Western Conference - Winner"),
        "nfl": ("(A) Conference Winner", "(N) Conference - Winner")}
SPLIT = "2026-11-10"
CELLS = [0]


def board():
    """{league: {day: {team: no-vig share of its conference market}}}"""
    out = {lg: {} for lg in CONF}
    for f in sorted(glob.glob(os.path.join("data", "sports", "futures", "*.json"))):
        day = os.path.basename(f)[:10]
        try:
            d = json.load(open(f))
        except ValueError:
            continue
        for lg, keys in CONF.items():
            row = {}
            for name, m in ((d.get("leagues") or {}).get(lg) or {}).get("markets", {}).items():
                if not any(name.endswith(k) for k in keys):
                    continue
                ps = {t: 1 / lib.dec(o) for t, o in (m.get("prices") or {}).items() if o}
                tot = sum(ps.values())
                if tot <= 0 or len(ps) < 10:
                    continue
                for t, p in ps.items():
                    row[str(t)] = p / tot
            if len(row) >= 20:
                out[lg][day] = row
    return out


class Cell:
    def __init__(self):
        self.r = []

    def add(self, won, p, d, day):
        self.r.append((bool(won), p, d, day))

    def line(self, name):
        CELLS[0] += 1
        n = len(self.r)
        if not n:
            return f"  {name:<74} n 0"
        w, e = sum(x[0] for x in self.r), sum(x[1] for x in self.r)
        v = sum(x[1] * (1 - x[1]) for x in self.r)
        z = (w - e) / math.sqrt(v) if v > 0 else 0.0
        flat = sum((x[2] - 1) if x[0] else -1 for x in self.r) / n
        s = f"  {name:<74} {w:>4} of {n:<4} against {e:6.1f}  z {z:+.2f}  flat {flat * 100:+6.1f}%"
        for h in ([x for x in self.r if x[3] < SPLIT], [x for x in self.r if x[3] >= SPLIT]):
            s += f" | {sum(x[0] for x in h)} of {len(h)} vs {sum(x[1] for x in h):.1f}" if h else " | -"
        return s


def logit(p):
    p = min(max(p, 1e-5), 1 - 1e-5)
    return math.log(p / (1 - p))


def prev(days, day, back):
    """The newest board day strictly before `day` (back=0) or at least `back` days before it."""
    import datetime as dt
    lim = (dt.date.fromisoformat(day) - dt.timedelta(days=back)).isoformat()
    ok = [d for d in days if d < day and d <= lim] if back else [d for d in days if d < day]
    return ok[-1] if ok else None


def main():
    out = []
    P = out.append
    B = board()
    for lg in ("nba", "nhl", "nfl"):
        days = sorted(B[lg])
        fin = [g for g in lib.finals(lg) if g["start"][:10] > "2026-10-02" and g["stype"] == "2"]
        P(f"===== {lg.upper()}: {len(days)} board days {days[0]}..{days[-1]}, {len(fin)} priced regular-season finals since 10/3")
        C = {}

        def add(name, won, p, d, day):
            C.setdefault(name, Cell()).add(won, p, d, day)
        for g in fin:
            day = (lib._t(g["start"]) - __import__("datetime").timedelta(hours=8)).strftime("%Y-%m-%d")   # the Pacific day
            d1, d7 = prev(days, day, 0), prev(days, day, 7)
            if not d1:
                continue
            now, was = B[lg][d1], (B[lg][d7] if d7 else {})
            mv = {t: logit(now[t]) - logit(was[t]) for t in now if t in was}
            rk = sorted(mv.values())
            hi = rk[int(len(rk) * 0.8)] if len(rk) >= 20 else None
            lo = rk[int(len(rk) * 0.2)] if len(rk) >= 20 else None
            ph, pa = 1 / lib.dec(g["mlh"]), 1 / lib.dec(g["mla"])
            for side, team, opp, o, won, _ in lib.sides(g):
                p = (ph if side == "home" else pa) / (ph + pa)
                d = lib.dec(o)
                oo = g["oh"] if side == "home" else g["oa"]
                oth = g["oa"] if side == "home" else g["oh"]
                po = None
                if oo and oth:
                    a, b = 1 / lib.dec(oo), 1 / lib.dec(oth)
                    po = a / (a + b)
                band = "dog +100..+350" if 100 <= o <= 350 else "small fav -150..-101" if -150 <= o <= -101 else \
                    "fav past -150" if o < -150 else None
                tags = ["BASE"]
                if hi is not None and team in mv:
                    if mv[team] >= hi and mv[team] > 0.05:
                        tags.append("S1 RISER (top fifth, 7 days)")
                    if mv[team] <= lo and mv[team] < -0.05:
                        tags.append("S1 FALLER (bottom fifth, 7 days)")
                    if opp in mv and mv[opp] >= hi and mv[opp] > 0.05:
                        tags.append("S1 FACING A RISER")
                    if opp in mv and mv[opp] <= lo and mv[opp] < -0.05:
                        tags.append("S1 FACING A FALLER")
                if team in now and opp in now:
                    if now[team] > now[opp]:
                        tags.append("S2 the futures board rates it ABOVE its opponent")
                    if now[team] >= 1.5 * now[opp]:
                        tags.append("S2 ... by 1.5x or more")
                for t in tags:
                    if band:
                        add(f"{t}: {band}", won, p, d, day)
                        if po is not None and oo and (100 <= oo <= 350 if band.startswith("dog") else True) and band.startswith("dog"):
                            add(f"{t}: dog +100..+350 at ESPN's OPEN", won, po, lib.dec(oo), day)
                    at = lib.ats(g, side)
                    if at is not None:
                        add(f"{t}: ATS", at > 0, 0.5, 1.909, day)
        for k in sorted(C):
            if len(C[k].r) >= 15:
                P(C[k].line(k))
    P(f"cells read: {CELLS[0]}")
    txt = "\n".join(out)
    print(txt)
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "s1_s2_the_futures_board_out.txt"), "w").write(txt + "\n")


if __name__ == "__main__":
    main()
