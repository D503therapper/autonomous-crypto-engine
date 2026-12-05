"""12/5 daily studies - the follow-ups (marked as follow-ups: cut AFTER the first run, to test the two findings).

  f4   THE BUILDING, college hoops: the home side by FIFTH of its building's home edge (the dose), the second
       definition (ONE season before instead of two), by month (Nov-Dec / Jan-Mar), with the home team laying points
       or getting them, and a random-set placebo on the spread cell
  f1   THE DECEMBER LEAGUE GAME: the home side laying points / getting points, the mates checked on TWO seasons, the
       placebo on the spread cell
python results/studies/daily_1205/s_follow.py [f4 f1]"""
import os
import random
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib  # noqa: E402
import st  # noqa: E402
import s_today as S  # noqa: E402


def ats_placebo(O, R, name, pool, n=2000):
    a = [r["ats"] for r in R.c[name] if r["ats"] is not None]
    b = [r["ats"] for r in R.c[pool] if r["ats"] is not None]
    if not a or len(b) < len(a):
        return
    got = sum(a) / len(a)
    rnd = random.Random(5)
    hit = sum(1 for _ in range(n) if sum(rnd.sample(b, len(a))) / len(a) <= got)
    O.p(f"  ATS placebo {name[:70]}: {hit} of {n} random sets of {pool[:40]} did as badly (cell {got * 100:+.1f}%, pool {sum(b) / len(b) * 100:+.1f}%)")


def f4():
    d1 = st.d1()
    for seasons_back, tag in ((2, "f4_ncaab_the_building_two_seasons"), (1, "f4_ncaab_the_building_one_season")):
        need = 12 if seasons_back == 2 else 7
        sums = defaultdict(lambda: [0.0, 0, 0.0, 0])
        rank = {}

        def every(g, sums=sums):
            if g["neutral"]:
                return
            a, b = sums[(g["season"], g["home"])], sums[(g["season"], g["away"])]
            a[0] += g["hs"] - g["as"]
            a[1] += 1
            b[2] += g["as"] - g["hs"]
            b[3] += 1

        def edges(s, sums=sums, rank=rank, need=need, back=seasons_back):
            if s not in rank:
                e = {}
                ss = [s - i for i in range(1, back + 1)]
                for t in {k[1] for k in sums if k[0] in ss}:
                    x = [sums.get((q, t)) for q in ss]
                    hn, rn = sum(v[1] for v in x if v), sum(v[3] for v in x if v)
                    if hn >= need and rn >= need:
                        e[t] = (sum(v[0] for v in x if v) / hn - sum(v[2] for v in x if v) / rn) / 2
                vals = sorted(e.values())
                rank[s] = {t: sum(1 for v in vals if v <= x) / len(vals) for t, x in e.items()} if len(vals) >= 20 else {}
            return rank[s]
        P = S.priced_by_id("ncaab")

        def make(g, side, me, th, r, hist):
            if g["neutral"]:
                return ()
            q = edges(g["season"]).get(g["home"])
            if q is None:
                return ()
            w = "the HOME team" if side == "home" else "the VISITOR"
            fifth = min(4, int(q * 5)) + 1
            out = [f"RANKED {w}", f"{w}, the building in fifth {fifth} of 5 (1 = the weakest home edge)"]
            if q <= 0.2:
                mth = g["start"][5:7]
                out.append(f"{w} in a WEAK building, {'Nov-Dec' if mth in ('11', '12') else 'Jan-Mar'}")
                p = P.get(g["id"])
                if p and p["sp"] is not None and p["sp"] != 0:
                    out.append(f"{w} in a WEAK building, the home team {'laying points' if p['sp'] < 0 else 'getting points'}")
                    if abs(p["sp"]) <= 4.5:
                        out.append(f"{w} in a WEAK building, a spread inside 5")
            return out
        O, R = S.run(tag, "ncaab", make, d1, every=every)
        for nm in ("the HOME team, the building in fifth 1 of 5 (1 = the weakest home edge)",
                   "the HOME team in a WEAK building, the home team laying points"):
            ats_placebo(O, R, nm, "RANKED the HOME team")
        O.save()


def f1():
    d1 = st.d1()
    mates, mates2 = defaultdict(set), defaultdict(set)
    for g in st.full("ncaab"):
        d = g["start"][5:10]
        if g["stype"] == "2" and not g["neutral"] and "01-10" <= d <= "03-08":
            mates[g["season"] + 1].add(frozenset((g["home"], g["away"])))
            mates2[g["season"] + 2].add(frozenset((g["home"], g["away"])))
    P = S.priced_by_id("ncaab")

    def make(g, side, me, th, r, hist):
        if g["start"][5:7] not in ("11", "12") or g["neutral"] or not mates.get(g["season"]):
            return ()
        w = "the HOME team" if side == "home" else "the VISITOR"
        pr = frozenset((g["home"], g["away"]))
        if pr not in mates[g["season"]]:
            return [f"CONTROL {w}, a non-league game Nov-Dec"]
        out = [f"{w} in a league game before Jan 1"]
        if pr in mates2.get(g["season"], ()):
            out.append(f"{w} in a league game before Jan 1, league mates in BOTH seasons before")
        p = P.get(g["id"])
        if p and p["sp"] is not None and p["sp"] != 0:
            out.append(f"{w} in a league game before Jan 1, the home team {'laying points' if p['sp'] < 0 else 'getting points'}")
            if p["sp"] <= -5:
                out.append(f"{w} in a league game before Jan 1, the home team laying 5+")
        return out
    O, R = S.run("f1_ncaab_the_december_league_game", "ncaab", make, d1)
    for nm in ("the HOME team in a league game before Jan 1", "the HOME team in a league game before Jan 1, the home team laying points"):
        ats_placebo(O, R, nm, "CONTROL the HOME team, a non-league game Nov-Dec")
    O.save()


if __name__ == "__main__":
    for w in sys.argv[1:] or ["f4", "f1"]:
        globals()[w]()
