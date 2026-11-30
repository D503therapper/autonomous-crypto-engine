"""11/30 daily studies - the controls on the cells of s_today.py that stood out (the cut was fixed before these ran):
  f5   S5  the college hoops DOG FACING a team off its season-low night: wins against the no-vig close, ESPN's open,
           a PRICE-MATCHED placebo, the dose (how far under its old low, how deep in the season), home / road,
           what the favorite did next, the engine's dog band
  f4   S4  the NBA DOG off its season-high night: the same controls
  f6   S6  the NBA East home dog against the West: the same controls + what the tip hour does
  f8   S8  the mountain team visiting another high floor: by the visitor's and the floor's height, league / not, the total
  f1   S1  the NBA total after a low overtime game: the cut moved (240 / 250 / 260; against the game's own total)
python results/studies/daily_1130/s_follow.py [f5 f4 f6 f8 f1]"""
import math
import os
import random
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib  # noqa: E402
import h  # noqa: E402
from core import LT, LH  # noqa: E402
import s_today as st  # noqa: E402


def hl_map(lg, minn, days, d1set=None):
    """{(gid, team): (state, how far past the old extreme, games before it, the last game)} - s_today.high_low's map."""
    pts, out, last = defaultdict(list), {}, {}
    for g in st.full(lg):
        ok = d1set is None or (str(g["home"]) in d1set and str(g["away"]) in d1set)
        for t, mine in ((g["home"], g["hs"]), (g["away"], g["as"])):
            k = (g["season"], t)
            p = last.get(k)
            if p and (st.ts(g["start"]) - st.ts(p[0])) / 3600.0 <= days * 24 + 6:
                out[(g["id"], t)] = p[1:]
            if ok and g["stype"] == "2":
                prev = pts[k]
                s, by = None, 0
                if len(prev) >= minn:
                    if mine > max(prev):
                        s, by = "high", mine - max(prev)
                    elif mine < min(prev):
                        s, by = "low", min(prev) - mine
                won = (g["hs"] > g["as"]) == (t == g["home"])
                last[k] = (g["start"], s, by, len(prev), won, t == g["home"])
                prev.append(mine)
    return out


class Rows:
    """rows of one flagged cell + its pool, with the controls printed the same way every time."""

    def __init__(self, O):
        self.O, self.c = O, defaultdict(list)

    def add(self, name, g, side):
        o = g["mlh"] if side == "home" else g["mla"]
        won = (g["hs"] > g["as"]) == (side == "home")
        p = lib.nv(g["mlh"], g["mla"])
        p = p if side == "home" else 1 - p
        oo = (g["oh"] if side == "home" else g["oa"]) if g.get("oh") and g.get("oa") else None
        self.c[name].append(dict(s=g["season"], o=o, won=won, p=p, oo=oo, ats=lib.ats(g, side)))

    def line(self, name, lo=100, hi=350, pool=None):
        rs = [r for r in self.c[name] if lo <= r["o"] <= hi]
        if not rs:
            self.O.p(f"{name[:86]:86s} -")
            return
        n = len(rs)
        w = sum(r["won"] for r in rs)
        ex = sum(r["p"] for r in rs)
        var = sum(r["p"] * (1 - r["p"]) for r in rs)
        roi = sum(lib.profit(r["won"], lib.dec(r["o"])) for r in rs) / n

        def half(a, b):
            x = [lib.profit(r["won"], lib.dec(r["o"])) for r in rs if a <= r["s"] <= b]
            return f"{sum(x) / len(x) * 100:+.1f}%/{len(x)}" if x else "-"
        op = [lib.profit(r["won"], lib.dec(r["oo"])) for r in rs if r["oo"] and lo - 60 <= r["oo"] <= hi + 150]
        seas = " ".join(f"{s % 100}:{sum(lib.profit(r['won'], lib.dec(r['o'])) for r in rs if r['s'] == s) / max(1, sum(1 for r in rs if r['s'] == s)) * 100:+.0f}/{sum(1 for r in rs if r['s'] == s)}"
                        for s in sorted({r["s"] for r in rs}))
        txt = (f"{name[:86]:86s} n {n:5d} won {w:4d} vs {ex:6.1f} expected (z {(w - ex) / math.sqrt(var):+.2f}) flat {roi * 100:+6.1f}%"
               f" | train {half(LT[0], LT[1])} held {half(LH[0], LH[-1])} | open {sum(op) / len(op) * 100:+.1f}%/{len(op)}" if op else
               f"{name[:86]:86s} n {n:5d} won {w:4d} vs {ex:6.1f} expected (z {(w - ex) / math.sqrt(var):+.2f}) flat {roi * 100:+6.1f}%"
               f" | train {half(LT[0], LT[1])} held {half(LH[0], LH[-1])} | open -")
        self.O.p(txt)
        self.O.p(f"      seasons {seas}")
        if pool:
            self.matched(name, pool, lo, hi)

    def matched(self, name, pool, lo, hi, n=2000, fade=True):
        """PRICE-MATCHED placebo: the same count out of each 25-cent price bin of the pool."""
        rs = [r for r in self.c[name] if lo <= r["o"] <= hi]
        bins = defaultdict(list)
        for r in self.c[pool]:
            if lo <= r["o"] <= hi:
                bins[int(r["o"] // 25)].append(lib.profit(r["won"], lib.dec(r["o"])))
        need = defaultdict(int)
        for r in rs:
            need[int(r["o"] // 25)] += 1
        got = sum(lib.profit(r["won"], lib.dec(r["o"])) for r in rs) / len(rs)
        rnd, hit = random.Random(11), 0
        for _ in range(n):
            tot = 0.0
            for b, k in need.items():
                tot += sum(rnd.sample(bins[b], min(k, len(bins[b]))))
            v = tot / len(rs)
            hit += (v <= got) if fade else (v >= got)
        self.O.p(f"      price-matched placebo: {hit} of {n} random same-price sets did as {'badly' if fade else 'well'}")

    def ats(self, name):
        x = [(r["s"], r["ats"]) for r in self.c[name] if r["ats"] is not None]
        if x:
            r = lib.summ(x, LT, LH)
            self.O.p(lib.fmt(name[:52] + " ATS", r))


def f_hl(lg, tag, minn, days, d1set, want):
    """want: 'low_across' (the side FACING a team off its season-low) / 'high_me' (the side off its season-high)."""
    O = h.Out(tag, LT, LH)
    R = Rows(O)
    m = hl_map(lg, minn, days, d1set)
    for g in st.priced(lg, d1set):
        for side, me_t, th_t in (("home", g["home"], g["away"]), ("away", g["away"], g["home"])):
            R.add("POOL every side", g, side)
            me, th = m.get((g["id"], me_t)), m.get((g["id"], th_t))
            x = th if want == "low_across" else me
            key = "low" if want == "low_across" else "high"
            other = me if want == "low_across" else th
            if not x or x[0] != key:
                continue
            R.add("THE CELL", g, side)
            R.add("... at home" if side == "home" else "... on the road", g, side)
            R.add("... past the old mark by 5+" if x[1] >= 5 else "... past the old mark by under 5", g, side)
            R.add("... 10+ games in" if x[2] >= 10 else f"... {minn}-9 games in", g, side)
            R.add("... that game was a WIN" if x[3] else "... that game was a LOSS", g, side)
            R.add("... that game was at home" if x[4] else "... that game was away", g, side)
            if other and other[0] == key:
                R.add("... (both teams in the same state)", g, side)
            R.add("... Nov-Dec" if g["start"][5:7] in ("11", "12") else "... Jan-Mar", g, side)
    for lo, hi, nm in ((100, 350, "DOG +100..+350"), (-150, -101, "SMALL FAV -150..-101"), (-100000, -151, "FAV PAST -150"),
                       (100, 199, "DOG +100..+199"), (200, 350, "DOG +200..+350")):
        O.p(f"== {nm}")
        R.line("POOL every side", lo, hi)
        R.line("THE CELL", lo, hi, pool="POOL every side" if lo >= 100 else None)
        if lo == 100 and hi == 350:
            for k in sorted(R.c):
                if k.startswith("..."):
                    R.line(k, lo, hi)
    R.ats("POOL every side")
    R.ats("THE CELL")
    O.save()
    return R


def f5():
    f_hl("ncaab", "f5_ncaab_the_dog_facing_a_team_off_its_season_low", 5, 6, st.d1(), "low_across")


def f4():
    f_hl("nba", "f4_nba_the_dog_off_its_season_high_night", 10, 4, None, "high_me")
    f_hl("nba", "f4b_nba_the_dog_facing_a_team_off_its_season_low", 10, 4, None, "low_across")
    f_hl("ncaab", "f4c_ncaab_the_dog_off_its_season_high_night", 5, 6, st.d1(), "high_me")


def f6():
    O = h.Out("f6_nba_the_east_home_dog_against_the_west", LT, LH)
    R = Rows(O)
    full = {g["id"]: g for g in st.full("nba")}
    for g in st.priced("nba"):
        he, ae = g["hn"] in st.EAST, g["an"] in st.EAST
        for side in ("home", "away"):
            R.add("POOL every side", g, side)
        R.add("POOL every home side", g, "home")
        if he and not ae:
            R.add("the EAST side at home against the West", g, "home")
            R.add("the WEST side on the road in the East", g, "away")
            f = full[g["id"]]
            loc = (int(g["start"][11:13]) + (f["tzo"] or -5)) % 24
            R.add("the EAST side at home against the West, a tip before 6 PM local" if loc < 18 and loc >= 10
                  else "the EAST side at home against the West, a night tip", g, "home")
        if ae and not he:
            R.add("the WEST side at home against the East", g, "home")
            R.add("the EAST side on the road in the West", g, "away")
        if he and ae:
            R.add("an EAST side at home against the East", g, "home")
        if not he and not ae:
            R.add("a WEST side at home against the West", g, "home")
    for lo, hi, nm in ((100, 350, "DOG +100..+350"), (-150, -101, "SMALL FAV"), (-100000, -151, "FAV PAST -150")):
        O.p(f"== {nm}")
        for k in sorted(R.c):
            R.line(k, lo, hi, pool="POOL every home side" if (k.startswith("the EAST side at home against the West") and lo == 100) else None)
    O.save()


def f8():
    O = h.Out("f8_ncaab_the_mountain_team_on_another_high_floor", LT, LH)
    d1set = st.d1()
    hh = st.home_height("ncaab")
    el = {g["id"]: g for g in st.full("ncaab")}
    met = defaultdict(int)                               # (season, pair) -> meetings: 2 = a league pair (home and home)
    fin = st.priced("ncaab", d1set)
    for g in st.full("ncaab"):
        met[(g["season"], frozenset((g["home"], g["away"])))] += 1
    for g in fin:
        f = el[g["id"]]
        s = g["season"]
        O.add("BASE true road side: ATS", s, None if g["neutral"] else lib.ats(g, "away"))
        st.tot_cells(O, "BASE every game", g)
        if g["neutral"] or f["elev"] is None:
            continue
        mine = hh.get((s, g["away"])) or hh.get((s - 1, g["away"]))
        if mine is None:
            continue
        a = lib.ats(g, "away")
        twice = met[(s, frozenset((g["home"], g["away"])))] >= 2
        for vlo, vhi, vn in ((1400, 9999, "4,600 ft+"), (1000, 1400, "3,300-4,600 ft"), (0, 600, "sea-level (under 2,000 ft)")):
            if not vlo <= mine < vhi:
                continue
            for flo, fhi, fn in ((1400, 9999, "a 4,600 ft+ floor"), (1000, 1400, "a 3,300-4,600 ft floor"), (1000, 9999, "any high floor (3,300 ft+)")):
                if flo <= f["elev"] < fhi:
                    O.add(f"the {vn} visitor on {fn}: ATS", s, a)
                    if fn.startswith("any") and vn != "3,300-4,600 ft":
                        O.add(f"the {vn} visitor on {fn}, {'met twice (a league pair)' if twice else 'met once'}: ATS", s, a)
                        st.tot_cells(O, f"the {vn} visitor on {fn}", g)
                        o = g["mla"]
                        pr = lib.profit(g["as"] > g["hs"], lib.dec(o))
                        if 100 <= o <= 350:
                            O.add(f"the {vn} visitor on {fn}: dog +100..+350", s, pr, o)
                        elif o < -100:
                            O.add(f"the {vn} visitor on {fn}: favorite", s, pr, o)
    O.show()
    for k in list(O.c):
        if k.endswith("ATS") and "BASE" not in k and len(O.c[k]) >= 100:
            O.placebo(k, "BASE true road side: ATS", fade=sum(p for _, p, _ in O.c[k]) / len(O.c[k]) < -0.043)
    O.save()


def f1():
    O = h.Out("f1_nba_the_total_after_a_low_overtime_game", LT, LH)
    pv = st.prevs("nba")
    pr = {g["id"]: g for g in st.priced("nba")}
    for g in st.priced("nba"):
        if g["total"] is None:
            continue
        st.tot_cells(O, "BASE every game", g)
        for t in (g["home"], g["away"]):
            p = pv.get((g["id"], t))
            if not p or p["periods"] <= 4 or (st.ts(g["start"]) - st.ts(p["start"])) / 3600.0 > 78:
                continue
            pts = p["hs"] + p["as"]
            for cut in (230, 240, 250, 260):
                st.tot_cells(O, f"a team off an overtime game under {cut}" if pts < cut else f"a team off an overtime game of {cut}+", g)
            pp = pr.get(p["id"])
            if pp and pp["total"] is not None:
                st.tot_cells(O, "a team off an overtime game that still stayed UNDER its own total" if pts < pp["total"]
                             else "a team off an overtime game that went OVER its own total", g)
                reg = pts - sum(int(x) for x in (pp["ls_h"] or "").split(",")[4:] + (pp["ls_a"] or "").split(",")[4:] if x)
                st.tot_cells(O, "... tied after regulation 15+ UNDER its total" if reg <= pp["total"] - 15 else
                             "... tied after regulation inside 15 of its total / over it", g)
    res = O.show()
    for k in res:
        if "BASE" not in k and "under" in k.rsplit(": ", 1)[1] and len(O.c[k]) >= 150:
            O.placebo(k, "TOTAL BASE every game: under")
    O.save()


if __name__ == "__main__":
    for w in sys.argv[1:] or ["f5", "f4", "f6", "f8", "f1"]:
        globals()[w]()
