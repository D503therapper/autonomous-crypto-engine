"""12/3 daily studies - the controls for the cells of s_today.py that moved (fixed after the first run, said so):

  f1   CBB   the RESUME DOG (S1: rated below the favorite, beat a team rated above it AND the favorite lost to a team
             rated below us) - is it the built upset-hangover ground (the last game a win)? the month, the site, how
             close the two ratings are, the dose (how many such wins)
  f7   CBB   the HOME DOG THAT LOST ITS LAST 3 AT HOME (S7) - is it the built cold dog (a 5+ game losing streak, -2)?
             the dose (the last 2 / 3 / 4 at home), the month
  f7n  NBA   the HOME FAVORITE THAT LOST ITS LAST 3 AT HOME and the road dog across it - the dose, the overall skid
python results/studies/daily_1203/s_follow.py [f1 f7 f7n]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import st  # noqa: E402
import s_today as S  # noqa: E402

mar, opp, site, hours = S.mar, S.opp, S.site, S.hours


def skid(lst, t):
    n = 0
    for x in reversed(lst):
        if mar(x, t) < 0:
            n += 1
        else:
            break
    return n


def f1():
    def make(g, side, me, th, r, hist):
        a, b = hist[(g["season"], me)], hist[(g["season"], th)]
        if len(a) < 5 or len(b) < 5 or r[me] >= r[th]:
            return ()
        wins = [x for x in a if mar(x, me) > 0 and r.get(opp(x, me), 1500) > r[th]]
        tl = [x for x in b if mar(x, th) < 0 and r.get(opp(x, th), 1500) < r[me]]
        out = ["RATED BELOW them, both 5+ games in"]
        if not (wins and tl):
            out.append("not a resume dog")
            if g["start"][5:7] not in ("11", "12") and (side == "away" or g.get("neutral")):
                out.append("CONTROL: not a resume dog | Jan-Mar | away from home")
            return out
        out.append("THE RESUME DOG")
        out.append("resume dog | our last game a WIN" if mar(a[-1], me) > 0 else "resume dog | our last game a LOSS")
        out.append("resume dog | that win was our LAST game" if wins[-1] is a[-1] else "resume dog | that win is older")
        out.append("resume dog | " + ("Nov-Dec" if g["start"][5:7] in ("11", "12") else "Jan-Mar"))
        out.append("resume dog | " + ("a neutral floor" if g.get("neutral") else "at home" if side == "home" else "on the road"))
        d = r[th] - r[me]
        out.append("resume dog | rated " + ("under 50 below them" if d < 50 else "50-149 below them" if d < 150 else "150+ below them"))
        out.append("resume dog | " + ("ONE such win" if len(wins) == 1 else "2+ such wins"))
        out.append("resume dog | " + ("they have ONE such loss" if len(tl) == 1 else "they have 2+ such losses"))
        out.append("resume dog | " + ("we are on a 5+ game skid" if skid(a, me) >= 5 else "no 5+ skid"))
        jm = g["start"][5:7] not in ("11", "12")
        away = side == "away" or g.get("neutral")
        out.append("THE WIRED CELL: resume dog | Jan-Mar | away from home (road / neutral)" if jm and away else
                   "resume dog | Jan-Mar | at home" if jm else "resume dog | Nov-Dec (any floor)")
        return out
    S.run("f1_ncaab_the_resume_dog_against_its_controls", "ncaab", make, d1set=st.d1(), bands=S.BANDS[:1])


def home_l(lg, tag, bands):
    def make(g, side, me, th, r, hist):
        if g.get("neutral"):
            return ()
        a, b = hist[(g["season"], me)], hist[(g["season"], th)]
        if len(a) < 6 or len(b) < 6:
            return ()
        home = me if side == "home" else th
        hl = hist[(g["season"], home)]
        res = [mar(q, home) > 0 for q in hl if site(q, home) == "h"]
        who = "WE are at home" if side == "home" else "ACROSS: they are at home"
        out = ["BOTH 6+ games in, a home floor"]
        if len(res) < 2:
            return out
        n = 0
        for w in reversed(res):
            if w:
                break
            n += 1
        sk = skid(hl, home)
        if n >= 2:
            out.append(f"{who} | lost the last 2+ at home")
        if n == 2:
            out.append(f"{who} | lost exactly the last 2 at home")
        if n >= 3:
            out.append(f"{who} | lost the last 3+ at home")
            out.append(f"{who} | lost the last 3+ at home | " + ("on a 5+ game losing streak" if sk >= 5 else "NOT on a 5+ losing streak"))
            out.append(f"{who} | lost the last 3+ at home | " + ("lost its last game" if sk >= 1 else "won its last game"))
            if lg == "ncaab":
                out.append(f"{who} | lost the last 3+ at home | " + ("Nov-Dec" if g["start"][5:7] in ("11", "12") else "Jan-Mar"))
        if n >= 4:
            out.append(f"{who} | lost the last 4+ at home")
        if n == 0 and len(res) >= 3 and all(res[-3:]):
            out.append(f"{who} | WON the last 3 at home (read before - the control)")
        return out
    S.run(tag, lg, make, d1set=st.d1() if lg == "ncaab" else None, bands=bands)


def f7():
    home_l("ncaab", "f7_ncaab_the_home_team_that_lost_its_last_3_at_home", S.BANDS)


def f7n():
    home_l("nba", "f7n_nba_the_home_team_that_lost_its_last_3_at_home", S.BANDS)


if __name__ == "__main__":
    for k in sys.argv[1:] or ["f1", "f7", "f7n"]:
        globals()[k]()
