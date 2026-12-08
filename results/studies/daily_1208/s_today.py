"""12/8 daily studies S1-S4 - questions SPORTS_FINDINGS.md has never answered (checked first with seen.py).
Yesterday's ⭐ lost with Dak Prescott throwing two interceptions and the card's own line under the pick saying the
Cowboys do not give the ball away. Every quarterback study so far read WHO starts (the change, the fill-in, the
regular's return - 10/8..12/7), a season's luck (the interception-luck dog weight, 11/4) or the college 400-yard
"monster game" (11/4). Nobody read THE QUARTERBACK'S OWN LAST GAME - the box line a bettor remembers all week:
  S1  NFL: THE QUARTERBACK THREW 2+ INTERCEPTIONS IN HIS LAST GAME (and 3+, in a loss / a win, the clean game, the side facing)
  S2  COLLEGE FOOTBALL: the same
  S3  NFL: THE BIG DAY (300+ yards or 3+ touchdown passes; 4+) AND THE DUD (15+ throws, under 5 yards a throw, no touchdown)
  S4  COLLEGE FOOTBALL: THE DUD (the big day is the 11/4 monster game - not re-run)
The state is read off the team's LAST game only (the QB file: the box score's top passer, 15+ throws) - nothing
about who throws tonight, so no look-ahead; one extra row, labelled, adds "and the same man threw the most tonight"
(partly decided by the game itself - the 10/14 leak - printed as a control, never a cell to bet).
Prices: ESPN's close at its own juice, regular season, 2018-26 (train 2018-21 / held 2022-26), wins against the
no-vig price, a price-matched placebo past |z| 2, ESPN's open and THE PAID FIRST FAIR LOOK (the odds history already
pulled - lib.load_football, the first look after both teams' last games; nothing pulled today) as second prices.
python results/studies/daily_1208/s_today.py [s1 s2 s3 s4]"""
import csv
import math
import os
import random
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib  # noqa: E402
import h  # noqa: E402
from core import LT, LH  # noqa: E402
import st  # noqa: E402

BANDS = (("dog +100..+350", 100, 350), ("small fav -150..-101", -150, -101), ("fav past -150", -100000, -151))
CELLS = []           # (study, cell, n, z, train roi, held roi) - every cell read today, for the family bar
MIN_ATT = 15         # a "last game" counts when the top passer threw this many


class Rows:
    """One study's rows: every cell as WINS AGAINST THE NO-VIG CLOSE, the halves, ESPN's open, the paid first fair
    look, a price-matched placebo."""

    def __init__(self, O, study, early=None):
        self.O, self.study, self.c, self.early = O, study, defaultdict(list), early or {}

    def add(self, name, g, side):
        o = g["mlh"] if side == "home" else g["mla"]
        won = (g["hs"] > g["as"]) == (side == "home")
        p = lib.nv(g["mlh"], g["mla"])
        p = p if side == "home" else 1 - p
        oo = (g["oh"] if side == "home" else g["oa"]) if g.get("oh") and g.get("oa") else None
        ep = lib.early_price(self.early, g["id"], side) if self.early else None
        self.c[name].append(dict(s=g["season"], o=o, won=won, p=p, oo=oo, ats=lib.ats(g, side), ep=ep[0] if ep else None))

    def line(self, name, band, lo, hi, pool=None):
        rs = [r for r in self.c[name] if lo <= r["o"] <= hi]
        if len(rs) < 20:
            self.O.p(f"  {name[:74]:74s} {band:22s} n {len(rs):5d} -")
            if not name.startswith("POOL") and "(control" not in name:
                CELLS.append((self.study, f"{name} | {band}", len(rs), 0.0, None, None))
            return None
        n = len(rs)
        w = sum(r["won"] for r in rs)
        ex = sum(r["p"] for r in rs)
        var = sum(r["p"] * (1 - r["p"]) for r in rs)
        z = (w - ex) / math.sqrt(var)
        pr = [(r["s"], lib.profit(r["won"], lib.dec(r["o"]))) for r in rs]
        roi = sum(p for _, p in pr) / n

        def half(a, b):
            x = [p for s, p in pr if a <= s <= b]
            return (sum(x) / len(x), len(x)) if x else (None, 0)
        tr, he = half(LT[0], LT[1]), half(LH[0], LH[-1])
        op = [lib.profit(r["won"], lib.dec(r["oo"])) for r in rs if r["oo"] and lo - 60 <= r["oo"] <= hi + 150]
        e_all = [r for r in self.c[name] if r["ep"] is not None and lo <= r["ep"] <= hi]     # the band ON the early price
        ep = [lib.profit(r["won"], lib.dec(r["ep"])) for r in e_all]
        up = sum(1 for s in sorted({s for s, _ in pr}) if sum(p for s2, p in pr if s2 == s) > 0)
        f = lambda x: f"{x[0] * 100:+6.1f}%/{x[1]}" if x[0] is not None else "-"    # noqa: E731
        self.O.p(f"  {name[:74]:74s} {band:22s} n {n:5d} won {w:5d} vs {ex:7.1f} (z {z:+.2f}) flat {roi * 100:+6.1f}% | train {f(tr)} held {f(he)}"
                 f" | {up} of {len({s for s, _ in pr})} seasons up | open " + (f"{sum(op) / len(op) * 100:+.1f}%/{len(op)}" if op else "-")
                 + " | paid first fair " + (f"{sum(ep) / len(ep) * 100:+.1f}%/{len(ep)} (won {sum(r['won'] for r in e_all)})" if ep else "-"))
        if not name.startswith("POOL") and "(control" not in name:
            CELLS.append((self.study, f"{name} | {band}", n, z, tr[0], he[0]))
        if pool and abs(z) >= 2.0:
            self.matched(name, pool, lo, hi, fade=z < 0)
        return z

    def matched(self, name, pool, lo, hi, n=2000, fade=True):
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
        self.O.p(f"        price-matched placebo: {hit} of {n} random same-price sets did as {'badly' if fade else 'well'}")

    def ats(self, name, pool=None):
        x = [(r["s"], r["ats"]) for r in self.c[name] if r["ats"] is not None]
        if len(x) < 20:
            return
        n = len(x)
        cov = sum(1 for _, p in x if p > 0)
        z = (cov - n / 2) / math.sqrt(n / 4)
        roi = sum(p for _, p in x) / n
        tr = [p for s, p in x if LT[0] <= s <= LT[1]]
        he = [p for s, p in x if LH[0] <= s <= LH[-1]]
        f = lambda v: f"{sum(v) / len(v) * 100:+6.1f}%/{len(v)}" if v else "-"    # noqa: E731
        up = sum(1 for s in sorted({s for s, _ in x}) if sum(p for s2, p in x if s2 == s) > 0)
        self.O.p(f"  {name[:74]:74s} {'ATS':22s} n {n:5d} covered {cov:5d} ({cov / n * 100:.1f}%, z {z:+.2f}) flat {roi * 100:+6.1f}% | train {f(tr)} held {f(he)}"
                 f" | {up} of {len({s for s, _ in x})} seasons up")
        if not name.startswith("POOL") and "(control" not in name:
            CELLS.append((self.study, f"{name} | ATS", n, z, sum(tr) / len(tr) if tr else None, sum(he) / len(he) if he else None))
        if pool and abs(z) >= 2.0:
            base = [p for r in self.c[pool] for p in [r["ats"]] if p is not None]
            rnd, hit = random.Random(11), 0
            for _ in range(2000):
                v = sum(rnd.sample(base, n)) / n
                hit += (v <= roi) if z < 0 else (v >= roi)
            self.O.p(f"        placebo: {hit} of 2000 random sets of spread sides did as {'badly' if z < 0 else 'well'}")

    def show(self, pool="POOL every side"):
        for k in sorted(self.c):
            for band, lo, hi in BANDS:
                self.line(k, band, lo, hi, pool=None if k.startswith("POOL") else pool)
            self.ats(k, pool=None if k.startswith("POOL") else pool)


def tot_lines(O, study, tot):
    for k in sorted(tot):
        x = tot[k]
        n = len(x)
        if n < 20:
            continue
        cov = sum(1 for _, p in x if p > 0)
        z = (cov - n / 2) / math.sqrt(n / 4)
        tr = [p for s, p in x if LT[0] <= s <= LT[1]]
        he = [p for s, p in x if LH[0] <= s <= LH[-1]]
        f = lambda v: f"{sum(v) / len(v) * 100:+6.1f}%/{len(v)}" if v else "-"    # noqa: E731
        O.p(f"  {k:74s} n {n:5d} won {cov:5d} ({cov / n * 100:.1f}%, z {z:+.2f}) flat {sum(p for _, p in x) / n * 100:+6.1f}% | train {f(tr)} held {f(he)}")
        if "every game" not in k:
            CELLS.append((study, k, n, z, sum(tr) / len(tr) if tr else None, sum(he) / len(he) if he else None))


# ------------------------------------------------------------------ the quarterback's last game
def qb_last(lg):
    """({(gid, team): the team's last QB row this season (15+ throws) with 'won' and 'days'}, {(gid, team): tonight's
    top passer}) off the QB file - one row a team-game, walk-forward inside a season."""
    rows = [r for r in csv.DictReader(open(os.path.join(lib.ROOT, "data", "sports", "players", f"{lg}.csv"))) if r.get("role") == "QB"]
    rows.sort(key=lambda r: (r["start"], r["gid"]))
    res = {g["id"]: g for g in st.full(lg)}
    last, out, now = {}, {}, {}
    for r in rows:
        g = res.get(r["gid"])
        if not g:
            continue
        k = (g["season"], r["team"])
        now[(r["gid"], r["team"])] = r["player"]
        p = last.get(k)
        if p:
            out[(r["gid"], r["team"])] = dict(p, days=(st.ts(r["start"]) - st.ts(p["start"])) / 86400)
        try:
            att = float(r["att"] or 0)
        except ValueError:
            att = 0
        if att >= MIN_ATT and g["stype"] == "2":
            home = str(g["home"]) == str(r["team"])
            won = (g["hs"] > g["as"]) == home
            last[k] = {"player": r["player"], "start": r["start"], "att": att, "yds": float(r["yds"] or 0),
                       "td": float(r["td"] or 0), "int": float(r["int"] or 0), "won": won}
        else:
            last.pop(k, None)                      # (a last game with no real passer on file = unread)
    return out, now


def qb_study(lg, tag, name, what):
    O = h.Out(tag, LT, LH)
    early = {g["id"]: g for g in lib.load_football(lg)}
    R = Rows(O, name, early)
    lastq, now = qb_last(lg)
    fin = [g for g in st.priced(lg) if g["season"] >= 2018]
    O.p(f"{name}: priced regular-season games {len(fin)}; team-games with a last game on file "
        f"{sum(1 for g in fin for t in (g['home'], g['away']) if (g['id'], str(t)) in lastq)}; games with a paid first fair look "
        f"{sum(1 for g in fin if lib.early_price(early, g['id'], 'home'))}")
    tot = defaultdict(list)
    for g in fin:
        qs = {}
        for side, me in (("home", g["home"]), ("away", g["away"])):
            q = lastq.get((g["id"], str(me)))
            qs[side] = q if q and q["days"] <= 16 else None
        for side, th in (("home", "away"), ("away", "home")):
            R.add("POOL every side", g, side)
            a, b = qs[side], qs[th]
            same = a and now.get((g["id"], str(g[side]))) == a["player"]
            if what == "picks":
                if a and a["int"] >= 2:
                    R.add("the QB threw 2+ interceptions in the team's last game", g, side)
                    R.add("  2+ interceptions in a LOSS" if not a["won"] else "  2+ interceptions in a WIN", g, side)
                    R.add("  2+ interceptions, at home tonight" if side == "home" else "  2+ interceptions, on the road tonight", g, side)
                    if same:
                        R.add("(control, look-ahead) 2+ interceptions and the same man threw the most tonight", g, side)
                if a and a["int"] >= 3:
                    R.add("the QB threw 3+ interceptions in the team's last game", g, side)
                if a and a["int"] == 0 and a["att"] >= 25:
                    R.add("(the mirror) a clean game: 25+ throws, no interception", g, side)
                if b and b["int"] >= 2:
                    R.add("the side FACING a QB off 2+ interceptions", g, side)
            else:
                big = a and (a["yds"] >= 300 or a["td"] >= 3)
                dud = a and a["td"] == 0 and a["yds"] < 5.0 * a["att"]
                if lg == "nfl":
                    if big:
                        R.add("the QB's BIG DAY last game (300+ yards or 3+ TD passes)", g, side)
                        R.add("  the big day in a WIN" if a["won"] else "  the big day in a LOSS", g, side)
                    if a and a["td"] >= 4:
                        R.add("the QB threw 4+ TD passes last game", g, side)
                    if b and (b["yds"] >= 300 or b["td"] >= 3):
                        R.add("the side FACING a QB off a big day", g, side)
                if dud:
                    R.add("the QB's DUD last game (15+ throws, under 5 yards a throw, no TD pass)", g, side)
                    R.add("  the dud in a LOSS" if not a["won"] else "  the dud in a WIN", g, side)
                    if same:
                        R.add("(control, look-ahead) the dud and the same man threw the most tonight", g, side)
                if b and b["td"] == 0 and b["yds"] < 5.0 * b["att"]:
                    R.add("the side FACING a QB off a dud", g, side)
        if g["total"] is not None and qs["home"] and qs["away"]:
            a, b = qs["home"], qs["away"]
            if what == "picks":
                k = "both QBs off 2+ interceptions" if a["int"] >= 2 and b["int"] >= 2 else \
                    "one QB off 2+ interceptions" if a["int"] >= 2 or b["int"] >= 2 else "neither"
            else:
                bg = lambda q: q["yds"] >= 300 or q["td"] >= 3                                   # noqa: E731
                dd = lambda q: q["td"] == 0 and q["yds"] < 5.0 * q["att"]                        # noqa: E731
                k = "both QBs off a big day" if bg(a) and bg(b) else "a QB off a dud in the game" if dd(a) or dd(b) else \
                    "one QB off a big day" if bg(a) or bg(b) else "neither"
            for nm, over in (("over", True), ("under", False)):
                p = lib.tot_profit(g, over)
                if p is not None:
                    if k != "neither":
                        tot[f"TOTAL {k}: {nm}"].append((g["season"], p))
                    tot[f"TOTAL every game: {nm}"].append((g["season"], p))
    R.show()
    tot_lines(O, name, tot)
    O.save()


def s1():
    qb_study("nfl", "s1_nfl_the_quarterbacks_interceptions_last_game", "S1 nfl", "picks")


def s2():
    qb_study("ncaaf", "s2_ncaaf_the_quarterbacks_interceptions_last_game", "S2 ncaaf", "picks")


def s3():
    qb_study("nfl", "s3_nfl_the_quarterbacks_big_day_and_dud", "S3 nfl", "day")


def s4():
    qb_study("ncaaf", "s4_ncaaf_the_quarterbacks_dud", "S4 ncaaf", "day")


def family():
    """The family bar: every cell read today counted together (Bonferroni at 5% two-sided)."""
    from statistics import NormalDist
    n = len(CELLS)
    if not n:
        return
    bar = NormalDist().inv_cdf(1 - 0.025 / n)
    lines = [f"cells read: {n}; by luck about {n * 0.0455:.0f} clear |z| 2; counted against all of them a cell needs |z| {bar:.2f}"]
    lines.append("(the look-ahead CONTROL rows are printed and not counted; the favorites past -150 are counted and left off this "
                 "list - the engine never bets them and the no-vig price runs under a big favorite's real chance)")
    for stn, cell, k, z, tr, he in sorted((c for c in CELLS if "fav past -150" not in c[1]), key=lambda c: -abs(c[3]))[:25]:
        both = tr is not None and he is not None and tr * he > 0
        lines.append(f"  z {z:+.2f}  n {k:5d}  {stn:9s} {cell[:100]:100s} train {'-' if tr is None else f'{tr * 100:+.1f}%'} held "
                     f"{'-' if he is None else f'{he * 100:+.1f}%'}{'' if both else '  (halves disagree)'}")
    by = defaultdict(int)
    for c in CELLS:
        by[c[0].split()[0]] += 1
    lines.append("by study: " + ", ".join(f"{k} {v}" for k, v in sorted(by.items())))
    print("\n".join(lines))
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "family_out.txt"), "w").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    for w in sys.argv[1:] or ["s1", "s2", "s3", "s4"]:
        globals()[w]()
    family()
