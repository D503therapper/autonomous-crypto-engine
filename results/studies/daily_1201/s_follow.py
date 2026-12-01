"""12/1 daily studies - the controls on the cells of s_today.py that stood out (each cut was fixed before these ran):
  f9   S9  the college hoops SMALL FAVORITE in its last game before 7+ days off: whoever it plays, the dose (5-6 /
           7-9 / 10+ days), December / the rest, home / road, against the spread, a price-matched placebo
  f7   S7  the NHL DOG in its last game before 3+ days off: whoever it plays, the dose, the favorite, the placebo
  f8   S8  the NFL game before the bye: the side going into it and the dog facing it, season by season
  f2   S2  the NHL altitude hangover: by the building it left, the gap, the placebo
  f6   S6  the NBA dog facing a team with 3+ days off coming (the placebo the right way round)
python results/studies/daily_1201/s_follow.py [f9 f7 f8 f2 f6]"""
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib  # noqa: E402
import h  # noqa: E402
from core import LT, LH  # noqa: E402
import st  # noqa: E402
import sf  # noqa: E402
import s_today as S  # noqa: E402


def gaps(lg, min_games=0):
    """{(gid, team): hours to the team's next regular-season game} (None = no next game / under min_games played)."""
    nx = S.nexts(lg)
    cnt, out = defaultdict(int), {}
    for g in st.full(lg):
        for t in (g["home"], g["away"]):
            n = nx.get((g["id"], t))
            if n and n["stype"] == "2" and cnt[(g["season"], t)] >= min_games:
                out[(g["id"], t)] = S.hours(g, n)
            cnt[(g["season"], t)] += 1
    return out


def show(tag, lg, flags, bands, d1set=None, well=()):
    O = h.Out(tag, LT, LH)
    R = sf.Rows(O)
    names = []
    for g in st.priced(lg, d1set):
        for side, me, th in S.sides(g):
            R.add("POOL every side", g, side)
            for nm in flags(g, side, me, th) or ():
                R.add(nm, g, side)
                if nm not in names:
                    names.append(nm)
    for lo, hi, word in bands:
        O.p(f"\n== {word}")
        R.line("POOL every side", lo, hi)
        for nm in names:
            n = sum(1 for r in R.c[nm] if lo <= r["o"] <= hi)
            if n >= 20:
                R.line(nm, lo, hi)
                if n >= 60:
                    R.matched(nm, "POOL every side", lo, hi, fade=nm not in well)
    O.p("\n== against the spread")
    for nm in ["POOL every side"] + names:
        R.ats(nm)
    O.save()


def f9():
    gp = gaps("ncaab", 3)

    def flags(g, side, me, th):
        a, b = gp.get((g["id"], me)), gp.get((g["id"], th))
        if a is None or b is None:
            return ()
        out = []
        dec = g["start"][5:7] == "12"
        if a >= 164:
            out.append("LAST GAME BEFORE 7+ DAYS OFF (whoever they play)")
            out.append("... in December" if dec else "... any other month")
            out.append("... at home" if side == "home" and not g["neutral"] else "... away / neutral")
            out.append("... 7-9 days off" if a < 236 else "... 10+ days off")
            out.append("... they play on" if b < 164 else "... they go into it too")
        elif a >= 116:
            out.append("CONTROL: last game before 5-6 days off")
        if b >= 164 and a < 164:
            out.append("ACROSS only: they go into 7+ days off, we play on")
        return out
    show("f9_ncaab_the_small_favorite_before_a_week_off", "ncaab", flags,
         ((-150, -101, "small favorite -150..-101"), (-400, -151, "favorite -151..-400"), (100, 350, "dog +100..+350")), d1set=st.d1())


def f7():
    for lg in ("nhl", "nba"):
        gp = gaps(lg)
        pv = st.prevs(lg)

        def flags(g, side, me, th, gp=gp, pv=pv):
            a, b = gp.get((g["id"], me)), gp.get((g["id"], th))
            if a is None or b is None:
                return ()
            out = []
            if a >= 96:
                out.append("LAST GAME BEFORE 3+ DAYS OFF (whoever they play)")
                out.append("... exactly 3 days (96-119 h)" if a < 120 else "... 4+ days (the breaks)")
                out.append("... at home" if side == "home" else "... on the road")
                p = pv.get((g["id"], me))
                out.append("... on a back-to-back tonight" if p and S.hours(p, g) <= S.B2B else "... not a back-to-back")
                out.append("... they play on" if b < 96 else "... they go into it too")
            elif a >= 72:
                out.append("CONTROL: last game before 2 full days off (72-95 h)")
            return out
        show(f"f7_{lg}_the_last_game_before_time_off", lg, flags,
             ((100, 350, "dog +100..+350"), (-150, -101, "small favorite -150..-101"), (-400, -151, "favorite -151..-400")))


def f8():
    gp = gaps("nfl")
    pv = st.prevs("nfl")

    def flags(g, side, me, th):
        a, b = gp.get((g["id"], me)), gp.get((g["id"], th))
        if a is None or b is None:
            return ()
        bye_a, bye_b = a >= 288, b >= 288
        out = []
        if bye_a and not bye_b:
            out.append("BEFORE ITS BYE (they play next week)")
            out.append("... at home" if side == "home" else "... on the road")
        if bye_b and not bye_a:
            out.append("FACING a team with its bye next")
            out.append("... facing it at home" if side == "home" else "... facing it on the road")
        return out
    show("f8_nfl_the_game_before_the_bye", "nfl", flags,
         ((100, 350, "dog +100..+350"), (-150, -101, "small favorite -150..-101"), (-1000, -151, "favorite past -150")),
         well=("BEFORE ITS BYE (they play next week)", "... at home", "... on the road"))


def f2():
    pv = st.prevs("nhl")
    el = {g["id"]: g for g in st.full("nhl")}

    def flags(g, side, me, th):
        mine = g["hn"] if side == "home" else g["an"]
        if mine in S.HIGH["nhl"] or (el[g["id"]]["elev"] or 0) >= 1000:
            return ()
        p, q = pv.get((g["id"], me)), pv.get((g["id"], th))
        a = p and p["hn"] in S.HIGH["nhl"] and p["home"] != me and S.hours(p, g) <= 80
        b = q and q["hn"] in S.HIGH["nhl"] and q["home"] != th and S.hours(q, g) <= 80
        out = []
        if a and not b:
            out.append("FIRST GAME AFTER A ROAD GAME AT ALTITUDE")
            out.append("... it left Denver" if p["hn"] == "Avalanche" else "... it left Salt Lake City")
            out.append("... it WON up there" if lib.won_g(p, me) else "... it LOST up there")
            out.append("... still on the road" if side == "away" else "... back home")
        pp = pv.get((g["id"], me))
        if pp and pp["home"] != me and pp["hn"] not in S.HIGH["nhl"] and S.hours(pp, g) <= 80 and side == "away" and not a:
            out.append("CONTROL: the second straight road game inside 3 days (no altitude)")
        return out
    show("f2_nhl_the_altitude_hangover", "nhl", flags,
         ((100, 350, "dog +100..+350"), (-150, -101, "small favorite -150..-101")))


def f6():
    gp = gaps("nba")

    def flags(g, side, me, th):
        a, b = gp.get((g["id"], me)), gp.get((g["id"], th))
        if a is None or b is None:
            return ()
        if b >= 96 and a < 96:
            return ["FACING a team with 3+ days off coming (we play on)",
                    "... their break is 4+ days" if b >= 120 else "... their break is 3 days"]
    show("f6_nba_facing_a_team_with_time_off_coming", "nba", flags, ((100, 350, "dog +100..+350"),),
         well=("FACING a team with 3+ days off coming (we play on)",))


if __name__ == "__main__":
    for w in sys.argv[1:] or ["f9", "f7", "f8", "f2", "f6"]:
        print(f"\n######## {w}")
        globals()[w]()
