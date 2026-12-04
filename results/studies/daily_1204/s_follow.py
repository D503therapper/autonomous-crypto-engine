"""12/4 daily studies - the controls on the cells of s_today.py that stood out (the cuts were fixed before these ran):
  f4   S4  FOOTBALL: the team that WON AND DID NOT COVER its last game (and the mirror, LOST AND COVERED) - one row a
           team-game at EVERY price: wins against the no-vig close, the cover rate with a placebo, both halves, every
           season, FBS-vs-FBS only, the dose (how far short of the number, how big a favorite it was), home / road,
           what the other team did last week, the engine's bands (the dog facing it, the dog itself, the small
           favorite), and the built college weights it could be hiding in (rule A, the blowout)
  f8   S8  THE UPSET VICTIM in the pros: one row a team-game at every price (NBA / NHL), the dose, by rest
python results/studies/daily_1204/s_follow.py [f4 f8]"""
import math
import os
import random
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib  # noqa: E402
import st  # noqa: E402
import s_today as S  # noqa: E402

OUT = []


def p(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    OUT.append(s)


def save(name):
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), name + "_out.txt"), "w").write("\n".join(OUT) + "\n")
    del OUT[:]


def rows_for(lg, keep=None):
    """One row a team-game (regular season, priced): the team's side tonight + what it did in its LAST game."""
    P = S.priced_by_id(lg)
    prev = st.prevs(lg, keep=lambda g: g["stype"] == "2")
    out = []
    for g in st.priced(lg):
        if keep and not keep(g):
            continue
        pn = lib.nv(g["mlh"], g["mla"])
        both = {}
        for side, me, th in S.sides(g):
            x = prev.get((g["id"], me))
            st_ = None
            if x and x["id"] in P:
                sp, ml = S.line_of(lg, x, me)
                m = S.mar(x, me)
                if sp is not None and m and m + sp:
                    st_ = dict(won=m > 0, cov=m + sp > 0, sp=sp, miss=m + sp, ml=ml, home=x["home"] == me, gap_h=S.hours(x, g))
            both[side] = st_
        for side, me, th in S.sides(g):
            o = g["mlh"] if side == "home" else g["mla"]
            out.append(dict(g=g, side=side, me=me, s=g["season"], o=o, p=pn if side == "home" else 1 - pn,
                            won=(g["hs"] > g["as"]) == (side == "home"), ats=lib.ats(g, side), last=both[side],
                            opp_last=both["away" if side == "home" else "home"], home=side == "home" and not g["neutral"],
                            month=g["start"][5:7]))
    return out


def ml_line(name, rs, lo=None, hi=None, halves=((2018, 2021), (2022, 2026))):
    if lo is not None:
        rs = [r for r in rs if lo <= r["o"] <= hi]
    if not rs:
        p(f"  {name[:74]:74s} -")
        return
    n, w = len(rs), sum(r["won"] for r in rs)
    ex = sum(r["p"] for r in rs)
    var = sum(r["p"] * (1 - r["p"]) for r in rs)
    roi = sum(lib.profit(r["won"], lib.dec(r["o"])) for r in rs) / n

    def half(a, b):
        x = [r for r in rs if a <= r["s"] <= b]
        if not x:
            return "-"
        return f"{sum(r['won'] for r in x)} vs {sum(r['p'] for r in x):.1f} ({sum(lib.profit(r['won'], lib.dec(r['o'])) for r in x) / len(x) * 100:+.1f}%/{len(x)})"
    p(f"  {name[:74]:74s} n {n:5d} won {w:4d} vs {ex:7.1f} (z {(w - ex) / math.sqrt(var):+.2f}) flat {roi * 100:+6.1f}% | "
      f"{halves[0][0]}-{halves[0][1] % 100} {half(*halves[0])} | {halves[1][0]}-{halves[1][1] % 100} {half(*halves[1])}")


def seasons(name, rs):
    by = defaultdict(list)
    for r in rs:
        by[r["s"]].append(r)
    p(f"      {name}: " + " ".join(f"{s % 100}:{sum(r['won'] for r in v) - sum(r['p'] for r in v):+.1f}/{len(v)}" for s, v in sorted(by.items())))


def ats_line(name, rs, pool=None, halves=((2018, 2021), (2022, 2026))):
    x = [r for r in rs if r["ats"] is not None]
    if not x:
        return
    n = len(x)
    cov = sum(1 for r in x if r["ats"] > 0)
    roi = sum(r["ats"] for r in x) / n

    def half(a, b):
        y_ = [r["ats"] for r in x if a <= r["s"] <= b]
        return f"{sum(y_) / len(y_) * 100:+.1f}%/{len(y_)}" if y_ else "-"
    txt = f"  {name[:74]:74s} ATS n {n:5d} covered {cov / n * 100:5.1f}% flat {roi * 100:+6.1f}% | {half(*halves[0])} | {half(*halves[1])}"
    if pool is not None:
        vals = [r["ats"] for r in pool if r["ats"] is not None]
        rnd = random.Random(5)
        lo = sum(1 for _ in range(2000) if sum(rnd.sample(vals, n)) / n <= roi)
        txt += f" | placebo: {lo} of 2000 random sets as bad, {2000 - lo} as good"
    p(txt)
    by = defaultdict(list)
    for r in x:
        by[r["s"]].append(r["ats"])
    p("      seasons ATS: " + " ".join(f"{s % 100}:{sum(v) / len(v) * 100:+.0f}/{len(v)}" for s, v in sorted(by.items())))


def f4():
    import sports_data as sd
    import sports_players as sp
    games = sd.load_games("ncaaf")
    for lg in ("ncaaf", "nfl"):
        R = rows_for(lg)
        p(f"\n################ {lg.upper()} - what the team did in its LAST game, one row a team-game, EVERY price ({len(R)} rows)")
        wnc = [r for r in R if r["last"] and r["last"]["won"] and not r["last"]["cov"]]
        wc = [r for r in R if r["last"] and r["last"]["won"] and r["last"]["cov"]]
        lc = [r for r in R if r["last"] and not r["last"]["won"] and r["last"]["cov"]]
        lnc = [r for r in R if r["last"] and not r["last"]["won"] and not r["last"]["cov"]]
        for nm, rs in (("every team-game", R), ("WON and COVERED the last game", wc), ("WON and DID NOT COVER the last game", wnc),
                       ("LOST and COVERED the last game", lc), ("lost and did not cover the last game", lnc)):
            ml_line(nm, rs)
            seasons("wins over the price by season", rs)
            ats_line(nm, rs, pool=R if rs is not R else None)
        p("\n-- THE WIN THAT DIDN'T COVER, cut")
        A = wnc
        ml_line("it was a 7+ favorite in that game", [r for r in A if r["last"]["sp"] <= -7])
        ats_line("it was a 7+ favorite in that game", [r for r in A if r["last"]["sp"] <= -7])
        ml_line("it was favored by under 7", [r for r in A if r["last"]["sp"] > -7])
        ats_line("it was favored by under 7", [r for r in A if r["last"]["sp"] > -7])
        ml_line("it missed the number by 7+", [r for r in A if r["last"]["miss"] <= -7])
        ats_line("it missed the number by 7+", [r for r in A if r["last"]["miss"] <= -7])
        ml_line("it missed the number by under 7", [r for r in A if r["last"]["miss"] > -7])
        ats_line("it missed the number by under 7", [r for r in A if r["last"]["miss"] > -7])
        ml_line("tonight at home", [r for r in A if r["home"]])
        ats_line("tonight at home", [r for r in A if r["home"]])
        ml_line("tonight not at home", [r for r in A if not r["home"]])
        ats_line("tonight not at home", [r for r in A if not r["home"]])
        ml_line("the other team did NOT also win without covering", [r for r in A if not (r["opp_last"] and r["opp_last"]["won"] and not r["opp_last"]["cov"])])
        ml_line("the other team is off a LOSS", [r for r in A if r["opp_last"] and not r["opp_last"]["won"]])
        ats_line("the other team is off a LOSS", [r for r in A if r["opp_last"] and not r["opp_last"]["won"]])
        ml_line("the other team is off a WIN", [r for r in A if r["opp_last"] and r["opp_last"]["won"]])
        ats_line("the other team is off a WIN", [r for r in A if r["opp_last"] and r["opp_last"]["won"]])
        for mm, word in ((("09",), "September"), (("10",), "October"), (("11", "12"), "November on")):
            ml_line(word, [r for r in A if r["month"] in mm])
            ats_line(word, [r for r in A if r["month"] in mm])
        if lg == "ncaaf":
            def fbs(r):
                f = sp.fbs_set(games, r["g"]["start"])
                return f is None or (r["g"]["home"] in f and r["g"]["away"] in f)
            B = [r for r in A if fbs(r)]
            ml_line("FBS against FBS only", B)
            ats_line("FBS against FBS only", B, pool=[r for r in R if fbs(r)])
        p("\n-- THE ENGINE'S BANDS (the close)")
        opp = {(r["g"]["id"], r["side"]) for r in A}
        face = [r for r in R if (r["g"]["id"], "away" if r["side"] == "home" else "home") in opp]
        face_wc = {(r["g"]["id"], r["side"]) for r in wc}
        ctl = [r for r in R if (r["g"]["id"], "away" if r["side"] == "home" else "home") in face_wc]
        ml_line("POOL: every dog +100..+350", R, 100, 350)
        ml_line("the DOG FACING a team that won and did not cover", face, 100, 350)
        seasons("by season", [r for r in face if 100 <= r["o"] <= 350])
        ml_line("the control: the dog facing a team that won AND covered", ctl, 100, 350)
        ml_line("the dog facing one, +100..+199", face, 100, 199)
        ml_line("the dog facing one, +200..+350", face, 200, 350)
        ml_line("the dog facing one that was a 7+ favorite", [r for r in face if True and any(
            a["g"]["id"] == r["g"]["id"] and a["side"] != r["side"] and a["last"]["sp"] <= -7 for a in A if a["g"]["id"] == r["g"]["id"])], 100, 350)
        ml_line("the dog facing one - and the dog itself is off a win", [r for r in face if r["last"] and r["last"]["won"]], 100, 350)
        ml_line("the dog facing one - and the dog itself is off a loss", [r for r in face if r["last"] and not r["last"]["won"]], 100, 350)
        ml_line("the team itself as a DOG +100..+350", A, 100, 350)
        seasons("by season", [r for r in A if 100 <= r["o"] <= 350])
        ml_line("the team itself as a small favorite -150..-101", A, -150, -101)
        ml_line("POOL: every small favorite -150..-101", R, -150, -101)
        ml_line("the team itself as a favorite -151..-400", A, -400, -151)
        ml_line("POOL: every favorite -151..-400", R, -400, -151)
        ml_line("the team itself past -400", A, -100000, -401)
        # price-matched placebo for the dog facing one
        cell = [r for r in face if 100 <= r["o"] <= 350]
        bins = defaultdict(list)
        for r in R:
            if 100 <= r["o"] <= 350:
                bins[int(r["o"] // 25)].append(lib.profit(r["won"], lib.dec(r["o"])))
        need = defaultdict(int)
        for r in cell:
            need[int(r["o"] // 25)] += 1
        got = sum(lib.profit(r["won"], lib.dec(r["o"])) for r in cell) / max(1, len(cell))
        rnd, hit = random.Random(11), 0
        for _ in range(2000):
            hit += sum(sum(rnd.sample(bins[b], min(k, len(bins[b])))) for b, k in need.items()) / max(1, len(cell)) <= got
        p(f"      price-matched placebo, the dog facing one: {hit} of 2000 random same-price sets did as badly")
        p("\n-- THE LOSS THAT COVERED (the moral victory), cut")
        ml_line("it was getting 7+ in that game", [r for r in lc if r["last"]["sp"] >= 7])
        ats_line("it was getting 7+ in that game", [r for r in lc if r["last"]["sp"] >= 7])
        ml_line("the team itself as a DOG +100..+350", lc, 100, 350)
        ml_line("the team itself as a small favorite -150..-101", lc, -150, -101)
        ml_line("the team itself as a favorite -151..-400", lc, -400, -151)
        o2 = {(r["g"]["id"], r["side"]) for r in lc}
        face2 = [r for r in R if (r["g"]["id"], "away" if r["side"] == "home" else "home") in o2]
        ml_line("the DOG FACING a team that lost and covered", face2, 100, 350)
    save("f4_football_the_win_that_did_not_cover")


def f8():
    for lg, cut in (("nba", -250), ("nhl", -200)):
        R = rows_for(lg)
        p(f"\n################ {lg.upper()} - THE UPSET VICTIM (lost the last game as a {cut} or shorter favorite), one row a team-game, every price")
        V = [r for r in R if r["last"] and not r["last"]["won"] and r["last"]["ml"] is not None and r["last"]["ml"] <= cut]
        W = [r for r in R if r["last"] and r["last"]["won"] and r["last"]["ml"] is not None and r["last"]["ml"] <= cut]
        ml_line("every team-game", R)
        ml_line("THE UPSET VICTIM, every price", V)
        seasons("wins over the price by season", V)
        ats_line("THE UPSET VICTIM", V, pool=R)
        ml_line("the control: WON the last game as that big a favorite", W)
        ml_line("the victim, lost that game at home", [r for r in V if r["last"]["home"]])
        ml_line("the victim, lost that game on the road", [r for r in V if not r["last"]["home"]])
        ml_line("the victim, plays again inside 29 hours (a second night)", [r for r in V if r["last"]["gap_h"] <= 29])
        ml_line("the victim, 29-53 hours on", [r for r in V if 29 < r["last"]["gap_h"] <= 53])
        ml_line("the victim, 53+ hours on", [r for r in V if r["last"]["gap_h"] > 53])
        ml_line("the victim was -400 or shorter", [r for r in V if r["last"]["ml"] <= -400])
        ml_line("the victim tonight at home", [r for r in V if r["home"]])
        ml_line("the victim tonight on the road", [r for r in V if not r["home"]])
        p("-- the engine's bands")
        ml_line("POOL: every dog +100..+350", R, 100, 350)
        ml_line("the victim as a DOG +100..+350", V, 100, 350)
        ml_line("the victim as a small favorite -150..-101", V, -150, -101)
        ml_line("the victim as a favorite -151..-400", V, -400, -151)
        o = {(r["g"]["id"], r["side"]) for r in V}
        face = [r for r in R if (r["g"]["id"], "away" if r["side"] == "home" else "home") in o]
        ml_line("the DOG FACING the victim", face, 100, 350)
        ml_line("the SMALL FAVORITE facing the victim", face, -150, -101)
        ml_line("POOL: every small favorite", R, -150, -101)
    save("f8_pros_the_upset_victim")


if __name__ == "__main__":
    for w in (sys.argv[1:] or ["f4", "f8"]):
        globals()[w]()
