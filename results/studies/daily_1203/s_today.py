"""12/3 daily studies - ten NEW reads (each checked against SPORTS_FINDINGS.md with seen.py first). Every cell is fixed
before the run; nothing from after the game; regular season; ESPN's close at its own juice unless it says EARLY.

THE THEME: the box columns and the schedule spots are read out (two months of daily tens). What was never put
against the price is what OUR OWN CARDS SELL A PICK WITH - the fact pools were built for words and never tested.
S1-S3, S5-S7 and S10 each take one card fact and ask whether a side that has it beats its price.

  s1   CBB      🏆 THE BEST WIN / THE BAD LOSS: the dog that already beat a team rated above tonight's favorite; the
                favorite that already lost to a team rated below tonight's dog (walk-forward Elo, D1 games)
  s2   NFL/CFB  the same in football
  s3   NHL/NBA/CBB  🥊 WHERE THEY GOT RUN: a road team routed on the road 3+ times this season (hockey by 3+ goals,
                hoops by 15+) and the home side across it; the home twin
  s4   NBA/NHL  EARLY price: the FRONT END of a back-to-back (plays again tomorrow) - the complement of the 12/1
                second-night read; at the close it was dead (10/12)
  s5   NHL/NBA/CBB  🚪 LEAKING LATELY: gave up 4+ goals / 120+ points / 80+ points in 3 of its last 5 - the side
                across it and the side itself
  s6   NHL/NBA/CBB  🧹 COMFORTABLE WINS LATELY: won 3 of its last 5 by 2+ goals / 10+ points; the mirror (lost 3 of 5 so)
  s7   NHL/NBA/CBB  🧳 THE LAST 3 THERE: the road team that won / lost its last 3 road games; the home team that lost
                its last 3 at home (the home WIN streak was read before - not re-run)
  s8   CBB      THE SHORTER NIGHT: both teams played yesterday - the side with 3+ fewer hours since its game ended
  s9   CBB      BACK HOME / OUT THE DOOR: the first home game after 3+ straight away, the first true road game after 4+
                straight at home (never the road opener - read before)
  s10  CBB      THE MORAL VICTORY AS A WEIGHT: the last game a loss by 6 or fewer to a team rated above tonight's
                opponent (the owner's rule keeps it off the CARD - does it belong in the READ?)
python results/studies/daily_1203/s_today.py [s1 ... s10]"""
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib  # noqa: E402
import h  # noqa: E402
import st  # noqa: E402
import y  # noqa: E402  (the 12/1 machinery: run_rows, nexts, hours, early_of, sides)
import s_early  # noqa: E402  (the 12/2 early-price printer)
import math  # noqa: E402

B2B = 29.0
hours, sides = y.hours, y.sides
BANDS = ((100, 350, "dog +100..+350"), (-150, -101, "small fav -150..-101"), (-400, -151, "favorite -151..-400"))
ROUT = {"nhl": 3, "nba": 15, "ncaab": 15}
LEAK = {"nhl": 4, "nba": 120, "ncaab": 80}
COMFY = {"nhl": 2, "nba": 10, "ncaab": 10}


def walk(lg, visit, d1set=None, k=20.0, hfa=60.0):
    """Every finished game oldest first; visit(g, r, hist) is called BEFORE the game is known: r = {team: Elo now},
    hist[(season, team)] = the team's regular-season games so far (college: D1-vs-D1 only when d1set is given).
    A third of the gap to 1500 comes off each new season; a game with a non-D1 team moves no rating."""
    r, seas, hist = {}, {}, defaultdict(list)
    for g in st.full(lg):
        s = g["season"]
        ok = d1set is None or (str(g["home"]) in d1set and str(g["away"]) in d1set)
        for t in (g["home"], g["away"]):
            if seas.get(t) != s:
                r[t] = 1500 + (r.get(t, 1500) - 1500) * (2 / 3)
                seas[t] = s
        if g["stype"] == "2" and ok:
            visit(g, r, hist)
        if not ok:
            continue
        rh, ra = r[g["home"]], r[g["away"]]
        pe = 1 / (1 + 10 ** (-((rh - ra) + (0 if g.get("neutral") else hfa)) / 400))
        m = g["hs"] - g["as"]
        d = k * math.log(abs(m) + 1) * ((1.0 if m > 0 else 0.0 if m < 0 else 0.5) - pe)
        r[g["home"]], r[g["away"]] = rh + d, ra - d
        if g["stype"] == "2":
            hist[(s, g["home"])].append(g)
            hist[(s, g["away"])].append(g)


def mar(g, t):
    return (g["hs"] - g["as"]) if g["home"] == t else (g["as"] - g["hs"])


def opp(g, t):
    return g["away"] if g["home"] == t else g["home"]


def site(g, t):
    return "n" if g.get("neutral") else ("h" if g["home"] == t else "a")


def flagged(lg, make, d1set=None):
    """{(gid, side): [cell names]} from make(g, side, me, th, r, hist)."""
    F = {}

    def visit(g, r, hist):
        for side, me, th in sides(g):
            x = make(g, side, me, th, r, hist)
            if x:
                F[(g["id"], side)] = x
    walk(lg, visit, d1set)
    return F


def run(tag, lg, make, d1set=None, bands=BANDS):
    F = flagged(lg, make, d1set)
    y.run_rows(tag, lg, lambda g, side, me, th: F.get((g["id"], side)) or (), d1set=d1set, bands=bands)


# ------------------------------------------------------------------ S1 / S2 the best win, the bad loss
def best_win(min_games, gap=0.0):
    def make(g, side, me, th, r, hist):
        a, b = hist[(g["season"], me)], hist[(g["season"], th)]
        if len(a) < min_games or len(b) < min_games:
            return ()
        out = [f"BOTH {min_games}+ games in"]
        wins = [x for x in a if mar(x, me) > 0]
        losses = [x for x in a if mar(x, me) < 0]
        twins = [x for x in b if mar(x, th) > 0]
        tloss = [x for x in b if mar(x, th) < 0]
        bw = any(r.get(opp(x, me), 1500) > r[th] + gap for x in wins)
        bl = any(r.get(opp(x, me), 1500) < r[th] - gap for x in losses)
        tbw = any(r.get(opp(x, th), 1500) > r[me] + gap for x in twins)
        tbl = any(r.get(opp(x, th), 1500) < r[me] - gap for x in tloss)
        if r[me] < r[th]:
            out.append("RATED BELOW them")
            out.append("rated below them | WE BEAT a team rated above THEM" if bw else "rated below them | no such win")
            if bw and any(r.get(opp(x, me), 1500) > r[th] + 50 for x in wins):
                out.append("rated below them | we beat a team rated 50+ above them")
            if bw and any(r.get(opp(x, me), 1500) > r[th] + gap and site(x, me) != "h" for x in wins):
                out.append("rated below them | we beat a team rated above them AWAY from home")
            out.append("rated below them | THEY LOST to a team rated below US" if tbl else "rated below them | they have no such loss")
            if bw and tbl:
                out.append("rated below them | BOTH: we beat a better one and they lost to a worse one")
            if not bw and not tbl:
                out.append("rated below them | NEITHER")
        else:
            out.append("RATED ABOVE them")
            out.append("rated above them | WE LOST to a team rated below THEM" if bl else "rated above them | no such loss")
            out.append("rated above them | THEY BEAT a team rated above US" if tbw else "rated above them | they have no such win")
        return out
    return make


def s1():
    run("s1_ncaab_the_best_win_and_the_bad_loss", "ncaab", best_win(5), d1set=st.d1())


def fbs_like():
    """Teams with 8+ games in the files in a season = the top division (an FCS school shows up for a buy game or two)."""
    n = defaultdict(int)
    for g in st.full("ncaaf"):
        n[(g["season"], g["home"])] += 1
        n[(g["season"], g["away"])] += 1
    return {str(t) for (s, t), k in n.items() if k >= 8}


def s2():
    run("s2_ncaaf_the_best_win_and_the_bad_loss", "ncaaf", best_win(4), d1set=fbs_like())
    run("s2_nfl_the_best_win_and_the_bad_loss", "nfl", best_win(4))


# ------------------------------------------------------------------ S3 where they got run
def got_run(lg):
    cut = ROUT[lg]

    def make(g, side, me, th, r, hist):
        if g.get("neutral"):
            return ()
        a, b = hist[(g["season"], me)], hist[(g["season"], th)]
        if len(a) < 8 or len(b) < 8:
            return ()
        out = ["BOTH 8+ games in, a home floor"]
        my_site = "h" if side == "home" else "a"
        th_site = "a" if side == "home" else "h"
        mine = [x for x in a if site(x, me) == my_site]
        theirs = [x for x in b if site(x, th) == th_site]
        mr = sum(1 for x in mine if mar(x, me) <= -cut)
        tr = sum(1 for x in theirs if mar(x, th) <= -cut)
        w = "on the road" if side == "away" else "at home"
        tw = "on the road" if side == "home" else "at home"
        if tr >= 3:
            out.append(f"ACROSS: they are {tw} and got run {tw} 3+ times this season")
            if len(theirs) >= 5 and tr / len(theirs) >= 0.4:
                out.append(f"ACROSS: they are {tw} and got run in 40%+ of their games {tw}")
            if mr == 0:
                out.append(f"ACROSS: they got run {tw} 3+ times, we never {w}")
        elif len(theirs) >= 4 and tr == 0:
            out.append(f"ACROSS: they are {tw} and never got run {tw} (4+ games there)")
        if mr >= 3:
            out.append(f"WE are {w} and got run {w} 3+ times this season")
        return out
    return make


def s3():
    for lg in ("nhl", "nba"):
        run(f"s3_{lg}_where_they_got_run", lg, got_run(lg))
    run("s3_ncaab_where_they_got_run", "ncaab", got_run("ncaab"), d1set=st.d1())


# ------------------------------------------------------------------ S4 the front end at the early price
def s4():
    for lg, mo, yrs in (("nba", lib.nba_morning(), ((2020, 2022), [2023, 2024, 2025, 2026])),
                        ("nhl", lib.nhl_morning(), ((2021, 2023), [2024, 2025, 2026]))):
        O = h.Out(f"s4_{lg}_early_the_front_end_of_a_back_to_back", *yrs)
        pv, nx = st.prevs(lg), y.nexts(lg)
        C = defaultdict(list)
        for g in st.priced(lg):
            pc = lib.nv(g["mlh"], g["mla"])
            for side, me, th in sides(g):
                e = y.early_of(g, side, mo)
                if not e:
                    continue
                eo, ep, src = e
                won = (g["hs"] > g["as"]) == (side == "home")
                row = dict(s=g["season"], eo=eo, ep=ep, co=g["mlh"] if side == "home" else g["mla"],
                           cp=pc if side == "home" else 1 - pc, won=won, src=src)

                def st_(t):
                    p, n = pv.get((g["id"], t)), nx.get((g["id"], t))
                    return bool(p and hours(p, g) <= B2B), bool(n and n["stype"] == "2" and hours(g, n) <= B2B), n
                b1, f1, n1 = st_(me)
                b2, f2, _ = st_(th)
                names = ["EVERY side"]
                if f1 and not b1:
                    names.append("FRONT END: plays again tomorrow (not a second night tonight)")
                    names.append("front end | " + ("on the road tonight" if side == "away" else "at home tonight"))
                    names.append("front end | tomorrow " + ("at home" if n1["home"] == me else "on the road"))
                    if not f2 and not b2:
                        names.append("front end | they are in neither spot")
                if f2 and not b2 and not f1 and not b1:
                    names.append("ACROSS: they play again tomorrow, we are in neither spot")
                if not f1 and not b1 and not f2 and not b2:
                    names.append("neither side in either spot")
                for nm in names:
                    C[nm].append(row)
        s_early.early_print(O, C, ((100, 350, "DOG +100..+350 at the EARLY price"),
                                   (-150, -101, "SMALL FAVORITE -150..-101 at the EARLY price")),
                            placebo=(("FRONT END: plays again tomorrow (not a second night tonight)", True),
                                     ("front end | on the road tonight", True), ("front end | at home tonight", True),
                                     ("ACROSS: they play again tomorrow, we are in neither spot", False)))
        O.save()


# ------------------------------------------------------------------ S5 / S6 the last five
def last5(lg, kind):
    def make(g, side, me, th, r, hist):
        a, b = hist[(g["season"], me)], hist[(g["season"], th)]
        if len(a) < 8 or len(b) < 8:
            return ()
        out = ["BOTH 8+ games in"]

        def cnt(lst, t):
            l5 = lst[-5:]
            if kind == "leak":
                return sum(1 for x in l5 if (x["as"] if x["home"] == t else x["hs"]) >= LEAK[lg])
            return sum(1 for x in l5 if mar(x, t) >= COMFY[lg]), sum(1 for x in l5 if mar(x, t) <= -COMFY[lg])
        if kind == "leak":
            m, t_ = cnt(a, me), cnt(b, th)
            if t_ >= 3:
                out.append("ACROSS: they leaked in 3+ of their last 5")
                if m <= 1:
                    out.append("ACROSS: they leaked in 3+ of their last 5, we in 1 or none")
            if t_ >= 4:
                out.append("ACROSS: they leaked in 4+ of their last 5")
            if m >= 3:
                out.append("WE leaked in 3+ of our last 5")
        else:
            (mw, ml), (tw, tl) = cnt(a, me), cnt(b, th)
            if mw >= 3:
                out.append("WE won 3+ of our last 5 comfortably")
                if tw <= 1:
                    out.append("WE won 3+ of our last 5 comfortably, they 1 or none")
            if tl >= 3:
                out.append("ACROSS: they lost 3+ of their last 5 badly")
            if ml >= 3:
                out.append("WE lost 3+ of our last 5 badly")
            if tw >= 3:
                out.append("ACROSS: they won 3+ of their last 5 comfortably")
        return out
    return make


def s5():
    for lg in ("nhl", "nba"):
        run(f"s5_{lg}_leaking_lately", lg, last5(lg, "leak"))
    run("s5_ncaab_leaking_lately", "ncaab", last5("ncaab", "leak"), d1set=st.d1())


def s6():
    for lg in ("nhl", "nba"):
        run(f"s6_{lg}_comfortable_wins_lately", lg, last5(lg, "comfy"))
    run("s6_ncaab_comfortable_wins_lately", "ncaab", last5("ncaab", "comfy"), d1set=st.d1())


# ------------------------------------------------------------------ S7 the last 3 there
def last3(g, side, me, th, r, hist):
    if g.get("neutral"):
        return ()
    a, b = hist[(g["season"], me)], hist[(g["season"], th)]
    if len(a) < 6 or len(b) < 6:
        return ()
    out = ["BOTH 6+ games in, a home floor"]

    def run3(lst, t, where):
        x = [mar(q, t) > 0 for q in lst if site(q, t) == where][-3:]
        return (all(x), not any(x)) if len(x) == 3 else (False, False)
    if side == "away":
        w, l_ = run3(a, me, "a")
        if w:
            out.append("WE are on the road and won our last 3 road games")
        if l_:
            out.append("WE are on the road and lost our last 3 road games")
        _, hl = run3(b, th, "h")
        if hl:
            out.append("ACROSS: they are at home and lost their last 3 at home")
    else:
        w, l_ = run3(b, th, "a")
        if w:
            out.append("ACROSS: they are on the road and won their last 3 road games")
        if l_:
            out.append("ACROSS: they are on the road and lost their last 3 road games")
        _, hl = run3(a, me, "h")
        if hl:
            out.append("WE are at home and lost our last 3 at home")
    return out


def s7():
    for lg in ("nhl", "nba"):
        run(f"s7_{lg}_the_last_3_there", lg, last3)
    run("s7_ncaab_the_last_3_there", "ncaab", last3, d1set=st.d1())


# ------------------------------------------------------------------ S8 the shorter night
def s8():
    pv = st.prevs("ncaab")

    def flags(g, side, me, th):
        p1, p2 = pv.get((g["id"], me)), pv.get((g["id"], th))
        if not p1 or not p2:
            return ()
        h1, h2 = hours(p1, g), hours(p2, g)
        if h1 > B2B or h2 > B2B:
            return ()
        out = ["BOTH played yesterday"]
        if h1 <= h2 - 3:
            out.append("the SHORTER night: 3+ fewer hours since our last tip")
        elif h2 <= h1 - 3:
            out.append("the LONGER night: 3+ more hours since our last tip")
        else:
            out.append("the same night's rest (inside 3 hours)")
        return out
    y.run_rows("s8_ncaab_the_shorter_night", "ncaab", flags, d1set=st.d1(), bands=BANDS)


# ------------------------------------------------------------------ S9 back home / out the door
def swing(g, side, me, th, r, hist):
    if g.get("neutral"):
        return ()
    a, b = hist[(g["season"], me)], hist[(g["season"], th)]
    if len(a) < 4 or len(b) < 4:
        return ()
    out = ["BOTH 4+ games in, a home floor"]

    def st_(lst, t, home_now):
        s3 = [site(q, t) for q in lst]
        if home_now:
            return len(s3) >= 3 and all(x != "h" for x in s3[-3:])
        return len(s3) >= 4 and all(x == "h" for x in s3[-4:]) and "a" in s3
    if side == "home":
        if st_(a, me, True):
            out.append("BACK HOME: our first home game after 3+ straight away")
        if st_(b, th, False):
            out.append("ACROSS: their first road game after 4+ straight at home (not their road opener)")
    else:
        if st_(a, me, False):
            out.append("OUT THE DOOR: our first road game after 4+ straight at home (not our road opener)")
        if st_(b, th, True):
            out.append("ACROSS: their first home game after 3+ straight away")
    return out


def s9():
    run("s9_ncaab_back_home_and_out_the_door", "ncaab", swing, d1set=st.d1())


# ------------------------------------------------------------------ S10 the moral victory as a weight
def moral(g, side, me, th, r, hist):
    a, b = hist[(g["season"], me)], hist[(g["season"], th)]
    if len(a) < 4 or len(b) < 4:
        return ()
    out = ["BOTH 4+ games in"]
    last = a[-1]
    if hours(last, g) > 8 * 24 or mar(last, me) >= 0:
        return out
    out.append("OFF A LOSS inside 8 days")
    m, ro = -mar(last, me), r.get(opp(last, me), 1500)
    better = ro > r[th]
    if m <= 6:
        out.append("lost by 6 or fewer to a team rated ABOVE tonight's opponent (the moral victory)" if better
                   else "lost by 6 or fewer to a team rated below tonight's opponent")
        if better and ro > r[th] + 100:
            out.append("lost by 6 or fewer to a team rated 100+ above tonight's opponent")
        if better and site(last, me) != "h":
            out.append("the moral victory, away from home")
    elif m >= 15:
        out.append("lost by 15+ to a team rated ABOVE tonight's opponent" if better
                   else "lost by 15+ to a team rated below tonight's opponent")
    else:
        out.append("lost by 7-14")
    return out


def s10():
    run("s10_ncaab_the_moral_victory_as_a_weight", "ncaab", moral, d1set=st.d1())


if __name__ == "__main__":
    todo = sys.argv[1:] or ["s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8", "s9", "s10"]
    for k in todo:
        globals()[k]()
