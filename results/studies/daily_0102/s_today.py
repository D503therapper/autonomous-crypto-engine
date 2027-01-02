"""1/2 daily studies - S8-S10 on the 12/5 rig (daily_1205/s_today.py: every finished game oldest first, ESPN's close at
its own juice, the open beside it, regular season, nothing from after the game). S1-S7 are s_nfl_playoffs.py.
Each checked against SPORTS_FINDINGS.md first: the NBA's two mile-high floors against the TOTAL were never read (the
11/11 study read college hoops, college football, hockey, the NFL and Coors Field); a team's LEAGUE record to date was
never read (the 11/14 conference-season study read the opener and the non-league record); the league opener's home
favorite was left "a WATCH, re-read after the 2026-27 openers" - those games are now on file. Cells fixed before the run.

  s8   NBA   THE TWO MILE-HIGH FLOORS (Denver, Salt Lake City): the total, the visitor on its second night, the game after
  s9   CBB   THE LEAGUE RECORD TO DATE (games between last season's league mates): unbeaten / winless, the league
             record against the whole record, the league margin against the non-league margin
  s10  CBB   THE LEAGUE OPENER'S HOME FAVORITE, with the 2026-27 openers in (the 11/14 watch)
python results/studies/daily_0102/s_today.py [s8 s9 s10]"""
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "daily_1205"))
import lib  # noqa: E402
import st  # noqa: E402
import s_today as T  # noqa: E402

run, mar, hours = T.run, T.mar, T.hours


def home_out():
    src = os.path.join(os.path.dirname(HERE), "daily_1205")      # (the 12/5 writer saves beside itself - bring ours home)
    for fn in os.listdir(src):
        if fn.startswith("s0102_"):
            os.replace(os.path.join(src, fn), os.path.join(HERE, fn[6:]))


def s8():
    full = {g["id"]: g for g in st.full("nba")}
    high = lambda g: (g.get("elev") or 0) >= 1200 and not g["neutral"]   # noqa: E731  (Denver 1,609 m, Salt Lake 1,288 m)
    prev = st.prevs("nba")

    def make(g, side, me, th, r, hist):
        f = full.get(g["id"]) or {}
        out = []
        if high(f):
            out.append("AT ALTITUDE: the home side" if side == "home" else "AT ALTITUDE: the visitor")
            p = prev.get((g["id"], me))
            if side == "away" and p and hours(p, g) <= 29:
                out.append("at altitude: the visitor on its second night")
            if side == "away" and p and high(p) and p["home"] != me:
                out.append("at altitude: the visitor's second straight game up there")
        else:
            p = prev.get((g["id"], me))
            if p and high(p) and p["home"] != me and hours(p, g) <= 80:
                out.append("THE GAME AFTER: first game inside 80 hours of a road game at altitude")
                out.append("the game after altitude, " + ("at home" if side == "home" else "on the road"))
                if hours(p, g) <= 29:
                    out.append("the game after altitude, the next night")
        return out

    def tot(g):
        f = full.get(g["id"]) or {}
        out = []
        if high(f):
            out.append("a game at altitude (Denver / Salt Lake City)")
            out.append("at altitude: Denver" if (f.get("elev") or 0) >= 1500 else "at altitude: Salt Lake City")
            p = prev.get((g["id"], g["away"]))
            if p and hours(p, g) <= 29:
                out.append("at altitude, the visitor on its second night")
            elif p:
                out.append("at altitude, the visitor rested")
            if g.get("total") and g["total"] >= 230:
                out.append("at altitude, a total of 230+")
        else:
            for t in (g["home"], g["away"]):
                p = prev.get((g["id"], t))
                if p and high(p) and p["home"] != t and hours(p, g) <= 80:
                    out.append("the game after a team's road game at altitude")
                    break
        return out
    run("s0102_s8_nba_the_mile_high_floors", "nba", make, tot=tot)


def _mates():
    mates = defaultdict(set)                       # season -> pairs that met Jan 10 - Mar 8 of the season BEFORE it
    for g in st.full("ncaab"):
        d = g["start"][5:10]
        if g["stype"] == "2" and not g["neutral"] and "01-10" <= d <= "03-08":
            mates[g["season"] + 1].add(frozenset((g["home"], g["away"])))
    return mates


def s9():
    d1set = st.d1()
    mates = _mates()

    def lg_games(hist, s, t):
        hs_ = hist.get((s, t)) or []
        lgs = [x for x in hs_ if frozenset((x["home"], x["away"])) in mates.get(s, ())]
        non = [x for x in hs_ if frozenset((x["home"], x["away"])) not in mates.get(s, ())]
        return hs_, lgs, non

    def make(g, side, me, th, r, hist):
        s = g["season"]
        if not mates.get(s) or frozenset((g["home"], g["away"])) not in mates[s] or g["neutral"]:
            return ()
        am, al, an = lg_games(hist, s, me)
        bm, bl, bn = lg_games(hist, s, th)
        out = []
        w = "at home" if side == "home" else "on the road"
        for who, t, (allg, lgs, non) in (("WE", me, (am, al, an)), ("ACROSS: THEY", th, (bm, bl, bn))):
            if len(lgs) < 3:
                continue
            lw = sum(1 for x in lgs if mar(x, t) > 0)
            if lw == len(lgs):
                out.append(f"{who} UNBEATEN in the league, 3+ league games in")
                if who == "WE":
                    out.append(f"WE unbeaten in the league, {w}")
                if len(lgs) >= 5:
                    out.append(f"{who} unbeaten in the league, 5+ in")
            if lw == 0:
                out.append(f"{who} WINLESS in the league, 3+ league games in")
                if who == "WE":
                    out.append(f"WE winless in the league, {w}")
                if len(lgs) >= 5:
                    out.append(f"{who} winless in the league, 5+ in")
            if len(non) >= 5 and len(lgs) >= 4:
                lm = sum(mar(x, t) for x in lgs) / len(lgs)
                nm = sum(mar(x, t) for x in non) / len(non)
                if lm - nm >= 8:
                    out.append(f"{who} 8+ points a game BETTER in the league than outside it (4+ / 5+ games)")
                if lm - nm <= -12:
                    out.append(f"{who} 12+ points a game WORSE in the league than outside it")
        if len(al) >= 4 and len(bl) >= 4 and len(am) >= 10 and len(bm) >= 10:
            lp = lambda x, t: sum(1 for y in x if mar(y, t) > 0) / len(x)   # noqa: E731
            dl = lp(al, me) - lp(bl, th)
            da = lp(am, me) - lp(bm, th)
            if dl >= 0.25 and da <= 0:
                out.append("THE LEAGUE RECORD SAYS US, the whole record says them (league win % .250+ better, overall no better)")
            if dl <= -0.25 and da >= 0:
                out.append("the league record says THEM, the whole record says us")
            if dl >= 0.4:
                out.append("league win % .400+ better than theirs")
            if dl <= -0.4:
                out.append("league win % .400+ worse than theirs")
        return out
    run("s0102_s9_ncaab_the_league_record", "ncaab", make, d1set)


def s10():
    d1set = st.d1()
    mates = _mates()
    seen = defaultdict(int)          # (season, team) -> league games played (walk order = start order)

    def make(g, side, me, th, r, hist):
        s = g["season"]
        if not mates.get(s) or frozenset((g["home"], g["away"])) not in mates[s] or g["neutral"]:
            return ()
        nm = sum(1 for x in hist.get((s, me)) or [] if frozenset((x["home"], x["away"])) in mates[s])
        nt = sum(1 for x in hist.get((s, th)) or [] if frozenset((x["home"], x["away"])) in mates[s])
        pg = T.priced_by_id("ncaab").get(g["id"]) or {}
        sp = pg.get("sp")
        if sp is None:
            return ()
        lay = (sp < 0) if side == "home" else (sp > 0)
        out = []
        if side == "home" and lay:
            out.append("LEAGUE OPENER (its 1st league game): the home side laying points" if nm == 0 else
                       "CONTROL league games 2+: the home side laying points")
            if nm == 0 and s >= 2026:
                out.append("league opener home side laying points, 2026-27 only")
            if nm == 0 and g["start"][5:7] in ("11", "12"):
                out.append("league opener home favorite, played before Jan 1")
            if nm == 0 and g["start"][5:7] == "01":
                out.append("league opener home favorite, played in January")
            if nm == 0 and nt >= 1:
                out.append("league opener home favorite, the visitor has played a league game")
        if side == "away" and not lay:
            out.append("league opener: the road side getting points (the home team's 1st league game)" if nt == 0 else
                       "CONTROL league games 2+: the road side getting points")
        return out
    run("s0102_s10_ncaab_the_league_opener", "ncaab", make, d1set)


def f9():
    """The follow-up to s9: is the winless / far-behind league dog only the built 5+ skid (11/3) said again?"""
    d1set = st.d1()
    mates = _mates()

    def make(g, side, me, th, r, hist):
        s = g["season"]
        if not mates.get(s) or frozenset((g["home"], g["away"])) not in mates[s] or g["neutral"]:
            return ()
        am = hist.get((s, me)) or []
        bm = hist.get((s, th)) or []
        al = [x for x in am if frozenset((x["home"], x["away"])) in mates[s]]
        bl = [x for x in bm if frozenset((x["home"], x["away"])) in mates[s]]
        skid = next((i for i, x in enumerate(reversed(am)) if mar(x, me) > 0), len(am))
        k = "on a 5+ skid (the built weight)" if skid >= 5 else "NOT on a 5+ skid"
        out = []
        if len(al) >= 3 and not any(mar(x, me) > 0 for x in al):
            out.append(f"winless in the league, {k}")
        if len(al) >= 4 and len(bl) >= 4 and len(am) >= 10 and len(bm) >= 10:
            lp = lambda x, t: sum(1 for y in x if mar(y, t) > 0) / len(x)   # noqa: E731
            if lp(al, me) - lp(bl, th) <= -0.4:
                out.append(f"league win % .400+ worse than theirs, {k}")
                if skid < 5:
                    out.append("league win % .400+ worse, no skid, " + ("Feb-Mar" if g["start"][5:7] in ("02", "03") else "before February"))
        return out
    run("s0102_f9_ncaab_the_league_record_without_the_skid", "ncaab", make, d1set)


if __name__ == "__main__":
    want = sys.argv[1:] or ["s8", "s9", "s10"]
    for nm in want:
        globals()[nm]()
    home_out()
