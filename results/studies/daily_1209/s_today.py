"""12/9 daily studies - the day's NEW reads (the well of conventional questions is dry - see README "Not re-run").

S1  THE INJURY HOLD AGAINST THE PRICE (hockey, college hoops - CLAUDE.md: "Hockey / baseball (not studied yet) keep the
    2+ out / 4+ questionable no-units rule"). The injury counts stamped on a game row before its start exist for THIS
    season only (new data no earlier study could see): the side with 2+ men counted out - as a dog +100..+350, as a
    small favorite -150..-101, against the spread (college) - against the side with 0-1, wins against the no-vig
    close and against ESPN's open; and by the gap to the other bench.
S2  THE SECOND LOOK AT THE PRICE (price_2nd, stamped on every leg from 11/23): the posted unit plays by what the second
    source said - confirmed / a different number / did not list the game - record, units, the close.
S3  MINUTES FROM THE FINAL TO THE GRADE (final_at.json keeps three days): every graded pick whose game's final stamp is
    on file - the grade's stamp minus the final's.

Read-only, no network.   python results/studies/daily_1209/s_today.py [s1|s2|s3]"""
import json
import math
import os
import random
import sys
from collections import defaultdict
from datetime import datetime

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd   # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))
CELLS = [0]


def dec(o):
    o = float(o)
    return 1 + (o / 100 if o > 0 else 100 / -o)


def num(x):
    try:
        v = float(x)
        return v if v == v else None
    except (TypeError, ValueError):
        return None


class Cell:
    """wins against the no-vig price: n, won, expected, z, flat ROI at the price."""
    def __init__(self):
        self.r = []                                           # (won, p no-vig, decimal price, day)

    def add(self, won, p, d, day=""):
        self.r.append((bool(won), p, d, day))

    def line(self, name, split=None):
        CELLS[0] += 1
        n = len(self.r)
        if not n:
            return f"  {name:<72} n 0"
        w = sum(x[0] for x in self.r)
        e = sum(x[1] for x in self.r)
        v = sum(x[1] * (1 - x[1]) for x in self.r)
        z = (w - e) / math.sqrt(v) if v > 0 else 0.0
        roi = sum((x[2] - 1) if x[0] else -1 for x in self.r) / n
        s = f"  {name:<72} {w:>4} of {n:<5} against {e:7.1f}  z {z:+.2f}  flat {roi * 100:+6.1f}%"
        if split:
            a = [x for x in self.r if x[3] < split]
            b = [x for x in self.r if x[3] >= split]
            for h in (a, b):
                if h:
                    hw, he = sum(x[0] for x in h), sum(x[1] for x in h)
                    s += f" | {hw} of {len(h)} vs {he:.1f}"
        return s

    def z(self):
        v = sum(x[1] * (1 - x[1]) for x in self.r)
        return (sum(x[0] for x in self.r) - sum(x[1] for x in self.r)) / math.sqrt(v) if v > 0 else 0.0


def band(o):
    return "dog" if 100 <= o <= 350 else "small fav" if -150 <= o <= -101 else "fav past -150" if o < -150 else None


def s1():
    out = ["S1  THE INJURY HOLD AGAINST THE PRICE - this season's games, the count stamped on the game row before the start",
           "    (wins against the no-vig price; the two halves are before / from 11/10)"]
    games = sd.load_games()
    for lg in ("nhl", "ncaab", "nba"):
        rows = []
        for g in games.values():
            if g.get("league") != lg or g.get("status") != "final" or (g.get("start") or "") < "2026-10-01":
                continue
            if str(g.get("stype") or "2") != "2":
                continue
            ih, ia = num(g.get("inj_home")), num(g.get("inj_away"))
            hs, as_ = num(g.get("home_score")), num(g.get("away_score"))
            if ih is None or ia is None or hs is None or as_ is None or hs == as_:
                continue
            rows.append((g, ih, ia, hs, as_))
        out.append(f"\n== {lg}: {len(rows)} finished games with both counts stamped; "
                   f"a side with 2+ counted out: {sum((ih >= 2) + (ia >= 2) for _, ih, ia, _, _ in rows)} of {2 * len(rows)} sides")
        C = defaultdict(Cell)
        for g, ih, ia, hs, as_ in rows:
            for which, tag in (("", "close"), ("_open", "open")):
                h, a = num(g.get("ml_home" + which)), num(g.get("ml_away" + which))
                if not h or not a:
                    continue
                ph, pa = 1 / dec(h), 1 / dec(a)
                p_home = ph / (ph + pa)
                for side, o, p, won, mine, his in (("home", h, p_home, hs > as_, ih, ia), ("away", a, 1 - p_home, as_ > hs, ia, ih)):
                    b = band(o)
                    if not b:
                        continue
                    day = g["start"][:10]
                    C[(tag, b, "2+ out" if mine >= 2 else "0-1 out")].add(won, p, dec(o), day)
                    if b != "fav past -150":
                        gap = mine - his
                        C[(tag, b, "2+ MORE out than the other bench" if gap >= 2 else "2+ FEWER out" if gap <= -2 else "within 1")].add(won, p, dec(o), day)
                        if mine >= 2 and his < 2:
                            C[(tag, b, "2+ out, the other bench 0-1 (the hold's cleanest case)")].add(won, p, dec(o), day)
                        if mine >= 4:
                            C[(tag, b, "4+ out")].add(won, p, dec(o), day)
            sp = num(g.get("spread_home"))
            if lg != "nhl" and sp is not None:
                m = hs - as_ + sp
                if m != 0:
                    for side, cov, mine, his in (("home", m > 0, ih, ia), ("away", m < 0, ia, ih)):
                        C[("close", "spread side", "2+ out" if mine >= 2 else "0-1 out")].add(cov, 0.5, dec(-110), g["start"][:10])
                        if mine - his >= 2:
                            C[("close", "spread side", "2+ MORE out than the other bench")].add(cov, 0.5, dec(-110), g["start"][:10])
        for k in sorted(C):
            out.append(C[k].line(" / ".join(k), split="2026-11-10"))
    txt = "\n".join(out)
    print(txt)
    open(os.path.join(OUT, "s1_the_injury_hold_against_the_price_out.txt"), "w").write(txt + "\n")


def s2():
    out = ["S2  THE SECOND LOOK AT THE PRICE - posted unit plays by what the second source said (price_2nd, from 11/23)"]
    clv = {}
    try:
        for r in json.load(open("data/sports/clv_record.json")).get("picks", []):
            clv[(r["date"], r["team"], r["market"])] = r.get("pts")
    except (OSError, ValueError):
        pass
    G = defaultdict(lambda: {"n": 0, "w": 0, "l": 0, "u": 0.0, "stake": 0.0, "pts": [], "open": 0})
    for r in json.load(open("data/sports/picks.json")):
        if r.get("lean") or len(r.get("legs") or []) != 1:
            continue
        leg = r["legs"][0]
        p2 = leg.get("price_2nd")
        if not isinstance(p2, dict):
            continue
        k = "confirmed (the same price / number, or better)" if p2.get("ok") is True else \
            "a different price / number" if p2.get("ok") is False else "the second source did not list the game"
        g = G[k]
        u = r.get("units") or 0.5
        if r.get("status") == "open":
            g["open"] += 1
            continue
        if r.get("status") not in ("won", "lost"):
            continue
        g["n"] += 1
        won = r["status"] == "won"
        g["w"] += won
        g["l"] += not won
        g["u"] += u * (dec(leg["odds"]) - 1) if won else -u
        g["stake"] += u
        pts = clv.get((r["date"], leg["team"], leg.get("market")))
        if pts is not None:
            g["pts"].append(pts)
    for k, g in sorted(G.items()):
        CELLS[0] += 1
        avg = sum(g["pts"]) / len(g["pts"]) if g["pts"] else 0.0
        out.append(f"  {k:<50} {g['w']}-{g['l']}  {g['u']:+.2f}u on {g['stake']:.1f}u"
                   f"  | the close: {sum(1 for x in g['pts'] if x > 0)} beat / {sum(1 for x in g['pts'] if x == 0)} same / "
                   f"{sum(1 for x in g['pts'] if x < 0)} worse, {avg:+.2f} pts a bet ({len(g['pts'])} on the close record) | open now {g['open']}")
    txt = "\n".join(out)
    print(txt)
    open(os.path.join(OUT, "s2_the_second_look_at_the_price_out.txt"), "w").write(txt + "\n")


def s3():
    out = ["S3  MINUTES FROM THE FINAL TO THE GRADE - every graded pick whose game's final stamp is still on file (three days)"]
    fa = json.load(open("data/sports/final_at.json"))

    def t(s):
        return datetime.strptime(str(s)[:16], "%Y-%m-%dT%H:%M")
    rows = []
    for r in json.load(open("data/sports/picks.json")):
        if r.get("settled") and len(r.get("legs") or []) == 1:
            gid = r["legs"][0].get("game_id")
            if gid in fa:
                rows.append((r["settled"], fa[gid], r["legs"][0]["team"], "board"))
    for p in json.load(open("data/sports/early.json")).get("picks", []):
        if p.get("result") and p.get("game_id") in fa and (p.get("graded") or p.get("settled")):
            rows.append((p.get("graded") or p.get("settled"), fa[p["game_id"]], p.get("team"), "early"))
    for settled, final, team, kind in sorted(rows):
        d = (t(settled) - t(final)).total_seconds() / 60
        out.append(f"  {kind:<6} {team:<22} final seen {final}  graded {settled}  {d:+.0f} min"
                   + ("   (graded by the hourly run before the watcher saw the final)" if d < 0 else ""))
    out.append("  (the 'graded' stamp is when the grader ran; the page follows by the push - see grade_time_out.txt for the commits)")
    txt = "\n".join(out)
    print(txt)
    open(os.path.join(OUT, "s3_minutes_from_the_final_to_the_grade_out.txt"), "w").write(txt + "\n")


if __name__ == "__main__":
    want = sys.argv[1:] or ["s1", "s2", "s3"]
    random.seed(1209)
    for w in want:
        {"s1": s1, "s2": s2, "s3": s3}[w]()
    print(f"\ncells read: {CELLS[0]}")
