"""11/30 daily studies S1-S10 - ten questions SPORTS_FINDINGS.md has never answered (checked first with seen.py).
"After overtime" was read for SIDES in every league (10/16-11/23) and never for the TOTAL; a team's season-high /
season-low night, the NBA's two conferences, the NFL team playing out the string, a mountain team down at sea level
as a SIDE (11/11 read its total) and the campus floor while the students are gone were never read at all.
What a team did before tonight (no look-ahead), ESPN's close at its own juice.  Cells fixed before the run.
  S1  NBA: THE TOTAL THE GAME AFTER OVERTIME
  S2  NHL: THE TOTAL THE GAME AFTER OVERTIME / A SHOOTOUT
  S3  COLLEGE HOOPS: THE TOTAL THE GAME AFTER OVERTIME (D1)
  S4  NBA: OFF ITS SEASON-HIGH / SEASON-LOW NIGHT (the side and the total)
  S5  COLLEGE HOOPS: OFF ITS SEASON-HIGH / SEASON-LOW NIGHT AGAINST A D1 TEAM (the side and the total)
  S6  NBA: EAST AGAINST WEST
  S7  NFL: PLAYING OUT THE STRING (from a team's 12th game: .333 or worse against .500 or better)
  S8  COLLEGE HOOPS: THE MOUNTAIN TEAM DOWN AT SEA LEVEL - THE SIDE
  S9  COLLEGE HOOPS: THE CAMPUS FLOOR WHILE THE STUDENTS ARE GONE (Dec 15 - Jan 5)
  S10 NBA / NHL: THE MOUNTAIN TEAM ON THE ROAD - THE SIDE (Nuggets, Jazz, Avalanche, Utah)
python results/studies/daily_1201/s_today.py [s1 ... s10]"""
import os
import pickle
import statistics
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib  # noqa: E402
import h  # noqa: E402
from core import LT, LH  # noqa: E402
import sports_data as sd  # noqa: E402
import sports_model as sm  # noqa: E402

REG = {"nba": 4, "nhl": 3, "ncaab": 2, "nfl": 4, "ncaaf": 4}


def ts(iso):
    return datetime.strptime(iso[:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc).timestamp()


def full(lg):
    """Every finished game (priced or not), oldest first, with what lib.all_finals leaves out: the periods played,
    the venue's height, the names."""
    cache = os.path.join(lib.CACHE, f"_full_{lg}.pkl")
    if os.path.exists(cache):
        return pickle.load(open(cache, "rb"))
    out = []
    for g in sm.finals(sd.load_games(lg), lg):
        try:
            hs, as_ = float(g["home_score"]), float(g["away_score"])
        except (ValueError, KeyError, TypeError):
            continue
        ls = [x for x in (g.get("ls_home") or "").split(",") if x != ""]
        out.append({"id": g["id"], "start": g["start"], "season": lib.season(g["start"]), "home": g["home"],
                    "away": g["away"], "hn": g.get("home_name"), "an": g.get("away_name"), "hs": hs, "as": as_,
                    "stype": str(g.get("stype") or "2"), "neutral": str(g.get("neutral")) == "1",
                    "periods": len(ls), "elev": lib.num(g.get("elev")), "tzo": lib.num(g.get("tzo"))})
    out.sort(key=lambda x: x["start"])
    pickle.dump(out, open(cache, "wb"))
    return out


def prevs(lg, keep=None):
    """{(gid, team): the team's previous game this season} (keep(g) filters which games count as a previous game)."""
    last, out = {}, {}
    for g in full(lg):
        for t in (g["home"], g["away"]):
            p = last.get((g["season"], t))
            if p:
                out[(g["id"], t)] = p
        if keep is None or keep(g):
            for t in (g["home"], g["away"]):
                last[(g["season"], t)] = g
    return out


def d1():
    import sports_ncaab_roster as nr
    return nr.d1_set(sd.load_games("ncaab")) or set()


def priced(lg, d1set=None):
    fin = [g for g in lib.finals(lg) if g["stype"] == "2"]
    if d1set is not None:
        fin = [g for g in fin if str(g["home"]) in d1set and str(g["away"]) in d1set]
    return fin


def side_cells(O, tag, g, side):
    s = g["season"]
    o = g["mlh"] if side == "home" else g["mla"]
    won = (g["hs"] > g["as"]) == (side == "home")
    pr = lib.profit(won, lib.dec(o))
    O.add(f"{tag}: ATS", s, lib.ats(g, side))
    if 100 <= o <= 350:
        O.add(f"{tag}: dog +100..+350", s, pr, o)
    elif -150 <= o <= -101:
        O.add(f"{tag}: small fav -150..-101", s, pr, o)
    elif o < -150:
        O.add(f"{tag}: fav past -150", s, pr, o)


def tot_cells(O, tag, g):
    O.add(f"TOTAL {tag}: over", g["season"], lib.tot_profit(g, True))
    O.add(f"TOTAL {tag}: under", g["season"], lib.tot_profit(g, False))


def finish(O, base_side="BASE", base_tot="BASE every game", minn=60):
    res = O.show()
    O.p("")
    for k, r in res.items():
        if "BASE" in k or not r or r["all"]["n"] < minn or not r["train"] or not r["held_all"]:
            continue
        kind = k.rsplit(": ", 1)[1]
        base = (f"TOTAL {base_tot}: " if k.startswith("TOTAL") else f"{base_side}: ") + kind
        b = res.get(base)
        if not b:
            continue
        d = r["all"]["roi"] - b["all"]["roi"]
        if abs(d) >= 0.05 and (r["train"]["roi"] - b["train"]["roi"]) * d > 0 and (r["held_all"]["roi"] - b["held_all"]["roi"]) * d > 0:
            O.placebo(k, base, fade=d < 0)
    O.p(f"cells: {len(res)}")
    O.save()


# ------------------------------------------------------------------ S1-S3 the total after overtime
def after_ot(lg, tag, days, d1set=None):
    O = h.Out(tag, LT, LH)
    pv = prevs(lg, keep=(lambda g: str(g["home"]) in d1set and str(g["away"]) in d1set) if d1set else None)
    n = 0
    for g in priced(lg, d1set):
        a, b = pv.get((g["id"], g["home"])), pv.get((g["id"], g["away"]))
        if not a or not b or g["total"] is None:
            continue
        n += 1

        def st(p):
            hrs = (ts(g["start"]) - ts(p["start"])) / 3600.0
            ot = p["periods"] > REG[lg] and hrs <= days * 24 + 6
            return ot, (p["periods"] - REG[lg]) if ot else 0, hrs
        (oa, na, ha), (ob, nb, hb) = st(a), st(b)
        tot_cells(O, "BASE every game", g)
        if oa or ob:
            tot_cells(O, f"a team off overtime inside {days} days", g)
            if (oa and ha <= 30) or (ob and hb <= 30):
                tot_cells(O, "a team off overtime LAST NIGHT", g)
            else:
                tot_cells(O, "a team off overtime, a day or more off since", g)
            if oa and not ob:
                tot_cells(O, "the HOME team alone off overtime", g)
            if ob and not oa:
                tot_cells(O, "the ROAD team alone off overtime", g)
            if max(na, nb) >= 2:
                tot_cells(O, "a team off 2+ overtimes" if lg != "nhl" else "a team off a SHOOTOUT", g)
            if lg == "nhl" and max(na, nb) == 1:
                tot_cells(O, "a team off a game settled in overtime (no shootout)", g)
            for p, o in ((a, oa), (b, ob)):
                if o:
                    pts = p["hs"] + p["as"]
                    hi = {"nba": 250, "nhl": 8, "ncaab": 170}[lg]
                    tot_cells(O, f"a team off an overtime game with {hi}+ on the board" if pts >= hi
                              else f"a team off an overtime game under {hi}", g)
        if oa and ob:
            tot_cells(O, "BOTH teams off overtime", g)
        # the sides, for the record only (answered 10/16-11/23): one line
        for side, me in (("home", oa), ("away", ob)):
            if me:
                side_cells(O, "SIDE (answered before) off overtime", g, side)
            side_cells(O, "BASE", g, side)
    O.p(f"priced games with a total and both teams' last game: {n}")
    finish(O)


def s1():
    after_ot("nba", "s1_nba_the_total_after_overtime", 3)


def s2():
    after_ot("nhl", "s2_nhl_the_total_after_overtime", 3)


def s3():
    after_ot("ncaab", "s3_ncaab_the_total_after_overtime", 4, d1())


# ------------------------------------------------------------------ S4 / S5 the season-high / season-low night
def high_low(lg, tag, minn, days, d1set=None):
    """{(gid, team): 'high' / 'low' / None} - the team's LAST game (inside `days`) was its most / fewest points of the
    season so far (regulation + overtime as scored), with `minn`+ games before it."""
    O = h.Out(tag, LT, LH)
    pts, out, last = defaultdict(list), {}, {}
    for g in full(lg):
        ok = d1set is None or (str(g["home"]) in d1set and str(g["away"]) in d1set)
        for t, mine in ((g["home"], g["hs"]), (g["away"], g["as"])):
            k = (g["season"], t)
            p = last.get(k)
            if p and (ts(g["start"]) - ts(p[0])) / 3600.0 <= days * 24 + 6:
                out[(g["id"], t)] = p[1]
            if ok and g["stype"] == "2":
                prev = pts[k]
                st = None
                if len(prev) >= minn:
                    st = "high" if mine > max(prev) else "low" if mine < min(prev) else None
                last[k] = (g["start"], st, mine)
                prev.append(mine)
    n = 0
    for g in priced(lg, d1set):
        a, b = out.get((g["id"], g["home"])), out.get((g["id"], g["away"]))
        n += 1
        tot_cells(O, "BASE every game", g)
        for side, me, th in (("home", a, b), ("away", b, a)):
            side_cells(O, "BASE", g, side)
            where = "at home" if side == "home" else "on the road"
            if me == "high":
                side_cells(O, "off its SEASON-HIGH night", g, side)
                side_cells(O, f"off its SEASON-HIGH night, {where}", g, side)
                if th != "high":
                    side_cells(O, "ACROSS: facing a team off its season-high night", g, "away" if side == "home" else "home")
            if me == "low":
                side_cells(O, "off its SEASON-LOW night", g, side)
                side_cells(O, f"off its SEASON-LOW night, {where}", g, side)
                if th != "low":
                    side_cells(O, "ACROSS: facing a team off its season-low night", g, "away" if side == "home" else "home")
            if me == "high" and th == "low":
                side_cells(O, "off its season-high against a team off its season-low", g, side)
            if me == "low" and th == "high":
                side_cells(O, "off its season-low against a team off its season-high", g, side)
        if "high" in (a, b):
            tot_cells(O, "a team off its season-high night", g)
        if "low" in (a, b):
            tot_cells(O, "a team off its season-low night", g)
        if a == "high" and b == "high":
            tot_cells(O, "BOTH off a season-high night", g)
        if a == "low" and b == "low":
            tot_cells(O, "BOTH off a season-low night", g)
        if {a, b} == {"high", "low"}:
            tot_cells(O, "one off its high, one off its low", g)
    O.p(f"priced games: {n}")
    finish(O)


def s4():
    high_low("nba", "s4_nba_off_the_season_high_or_low_night", 10, 4)


def s5():
    high_low("ncaab", "s5_ncaab_off_the_season_high_or_low_night", 5, 6, d1())


# ------------------------------------------------------------------ S6 the NBA, East against West
EAST = {"Hawks", "Celtics", "Nets", "Hornets", "Bulls", "Cavaliers", "Pistons", "Pacers", "Heat", "Bucks", "Knicks",
        "Magic", "76ers", "Raptors", "Wizards"}


def s6():
    O = h.Out("s6_nba_east_against_west", LT, LH)
    cross = defaultdict(lambda: [0, 0])                 # season -> [the West's wins, cross games] so far
    n = 0
    names = {}
    for g in full("nba"):
        names[g["home"]], names[g["away"]] = g["hn"], g["an"]
    fin = {g["id"]: g for g in priced("nba")}
    for f in full("nba"):
        if f["stype"] != "2":
            continue
        he, ae = f["hn"] in EAST, f["an"] in EAST
        g = fin.get(f["id"])
        if g:
            for side in ("home", "away"):
                side_cells(O, "BASE", g, side)
            tot_cells(O, "BASE every game", g)
        if he != ae:
            ww, nn = cross[f["season"]]
            if g:
                n += 1
                west = "away" if he else "home"
                east = "home" if he else "away"
                side_cells(O, "the WEST side in a cross-conference game", g, west)
                side_cells(O, "the EAST side in a cross-conference game", g, east)
                side_cells(O, "the WEST side " + ("on the road in the East" if west == "away" else "at home against the East"), g, west)
                side_cells(O, "the EAST side " + ("on the road in the West" if east == "away" else "at home against the West"), g, east)
                tot_cells(O, "a cross-conference game", g)
                if nn >= 40:
                    sh = ww / nn
                    if sh >= 0.55:
                        side_cells(O, "the WEST side when the West has won 55%+ of this season's cross games (40+ played)", g, west)
                        side_cells(O, "the EAST side when the West has won 55%+ of this season's cross games (40+ played)", g, east)
                    elif sh <= 0.45:
                        side_cells(O, "the EAST side when the East has won 55%+ of this season's cross games (40+ played)", g, east)
                        side_cells(O, "the WEST side when the East has won 55%+ of this season's cross games (40+ played)", g, west)
                    else:
                        side_cells(O, "the WEST side when the season's cross games are even (45-55%)", g, west)
            wwin = (f["hs"] > f["as"]) != he
            cross[f["season"]][0] += wwin
            cross[f["season"]][1] += 1
        elif g:
            tot_cells(O, "an all-East game" if he else "an all-West game", g)
    O.p(f"priced cross-conference games: {n};  the West's share of them a season: "
        + ", ".join(f"{s} {v[0]}/{v[1]}" for s, v in sorted(cross.items())))
    finish(O)


# ------------------------------------------------------------------ S7 the NFL team playing out the string
def s7():
    O = h.Out("s7_nfl_playing_out_the_string", LT, LH)
    rec = defaultdict(lambda: [0, 0, 0])                # (season, team) -> [wins, games, straight losses]
    fin = {g["id"]: g for g in priced("nfl")}
    n = 0
    for f in full("nfl"):
        if f["stype"] != "2":
            continue
        a, b = rec[(f["season"], f["home"])], rec[(f["season"], f["away"])]
        g = fin.get(f["id"])
        if g:
            late = a[1] >= 11 and b[1] >= 11
            tot_cells(O, "BASE every game", g)
            if late:
                tot_cells(O, "BASE game 12 on", g)
            for side, me, th in (("home", a, b), ("away", b, a)):
                side_cells(O, "BASE", g, side)
                if not late:
                    continue
                side_cells(O, "BASE game 12 on", g, side)
                wp, op = me[0] / me[1], th[0] / th[1]
                where = "at home" if side == "home" else "on the road"
                if wp <= 0.334 and op >= 0.5:
                    n += side == "home"
                    side_cells(O, "the .333-or-worse team against a .500+ team", g, side)
                    side_cells(O, f"the .333-or-worse team against a .500+ team, {where}", g, side)
                    side_cells(O, "ACROSS: the .500+ team against a .333-or-worse team", g, "away" if side == "home" else "home")
                    if me[2] >= 3:
                        side_cells(O, "the .333-or-worse team on a 3+ skid against a .500+ team", g, side)
                if wp <= 0.334 and op >= 0.6:
                    side_cells(O, "the .333-or-worse team against a .600+ team", g, side)
                if me[1] - me[0] >= 10:
                    side_cells(O, "the team with 10+ losses", g, side)
                if wp <= 0.334 and op <= 0.334:
                    side_cells(O, "the .333-or-worse team against another one", g, side)
                if 0.4 <= wp <= 0.6 and op <= 0.334:
                    side_cells(O, "the bubble team (.400-.600) against a .333-or-worse team", g, side)
            if late:
                wa, wb = a[0] / a[1], b[0] / b[1]
                if min(wa, wb) <= 0.334 and max(wa, wb) >= 0.5:
                    tot_cells(O, "a .333-or-worse team against a .500+ team", g)
                if max(wa, wb) <= 0.334:
                    tot_cells(O, "two .333-or-worse teams", g)
                if min(wa, wb) >= 0.6:
                    tot_cells(O, "two .600+ teams", g)
        hw = f["hs"] > f["as"]
        tie = f["hs"] == f["as"]
        for r, w in ((a, hw), (b, not hw)):
            r[1] += 1
            if not tie and w:
                r[0] += 1
                r[2] = 0
            elif not tie:
                r[2] += 1
    O.p(f"priced games, a .333-or-worse team against a .500+ team from game 12: {n}")
    finish(O, base_side="BASE game 12 on", base_tot="BASE game 12 on", minn=40)


# ------------------------------------------------------------------ S8 / S10 the mountain team down at sea level
def home_height(lg):
    """{(season, team): the median height (m) of its true home games that season (3+)}."""
    hs = defaultdict(list)
    for g in full(lg):
        if not g["neutral"] and g["elev"] is not None:
            hs[(g["season"], g["home"])].append(g["elev"])
    return {k: statistics.median(v) for k, v in hs.items() if len(v) >= 3}


def s8():
    O = h.Out("s8_ncaab_the_mountain_team_down_at_sea_level", LT, LH)
    d1set = d1()
    hh = home_height("ncaab")
    el = {g["id"]: g for g in full("ncaab")}
    pv = prevs("ncaab")
    n = 0
    for g in priced("ncaab", d1set):
        f = el[g["id"]]
        for side in ("home", "away"):
            side_cells(O, "BASE", g, side)
        tot_cells(O, "BASE every game", g)
        if g["neutral"] or f["elev"] is None:
            continue
        mine = hh.get((g["season"], g["away"])) or hh.get((g["season"] - 1, g["away"]))
        host = hh.get((g["season"], g["home"])) or f["elev"]
        if mine is None:
            continue
        side_cells(O, "BASE true road side", g, "away")
        if mine >= 1400 and f["elev"] < 600:
            n += 1
            side_cells(O, "the 4,600 ft+ team on a true road floor under 2,000 ft", g, "away")
            side_cells(O, "ACROSS: the sea-level home team hosting a 4,600 ft+ team", g, "home")
            p = pv.get((g["id"], g["away"]))
            first = not p or p["home"] == g["away"] or (ts(g["start"]) - ts(p["start"])) / 3600.0 > 96
            side_cells(O, "the 4,600 ft+ team down low, " + ("first game off the mountain" if first else "second+ game of the trip"), g, "away")
            if g["start"][5:7] in ("11", "12"):
                side_cells(O, "the 4,600 ft+ team down low, Nov-Dec", g, "away")
            else:
                side_cells(O, "the 4,600 ft+ team down low, Jan-Mar", g, "away")
        if 1000 <= mine < 1400 and f["elev"] < 600:
            side_cells(O, "the 3,300-4,600 ft team on a true road floor under 2,000 ft", g, "away")
        if mine >= 1400 and f["elev"] >= 1000:
            side_cells(O, "the 4,600 ft+ team on another high floor (3,300 ft+)", g, "away")
        if mine < 600 and host < 600:
            side_cells(O, "CONTROL: a sea-level team on a sea-level road floor", g, "away")
    O.p(f"priced D1 games, a 4,600 ft+ team on a true road floor under 2,000 ft: {n}")
    finish(O, base_side="BASE true road side")


HIGH = {"nba": {"Nuggets", "Jazz"}, "nhl": {"Avalanche", "Mammoth", "Utah Hockey Club", "Utah"}}


def s10():
    for lg in ("nba", "nhl"):
        O = h.Out(f"s10_{lg}_the_mountain_team_on_the_road", LT, LH)
        el = {g["id"]: g for g in full(lg)}
        pv = prevs(lg)
        n = 0
        for g in priced(lg):
            f = el[g["id"]]
            for side in ("home", "away"):
                side_cells(O, "BASE", g, side)
            tot_cells(O, "BASE every game", g)
            side_cells(O, "BASE road side", g, "away")
            if g["an"] in HIGH[lg] and g["hn"] not in HIGH[lg] and (f["elev"] or 0) < 600:
                n += 1
                side_cells(O, "the mountain team on a road floor under 2,000 ft", g, "away")
                side_cells(O, "ACROSS: the home team hosting the mountain team", g, "home")
                tot_cells(O, "the mountain team on a road floor under 2,000 ft", g)
                p = pv.get((g["id"], g["away"]))
                first = not p or p["home"] == g["away"]
                side_cells(O, "the mountain team down low, " + ("first game off the mountain" if first else "second+ game of the trip"), g, "away")
                if p and (ts(g["start"]) - ts(p["start"])) / 3600.0 <= 29:
                    side_cells(O, "the mountain team down low on a back-to-back", g, "away")
            if g["hn"] in HIGH[lg] and g["an"] not in HIGH[lg]:
                side_cells(O, "CONTROL (the built altitude ground): the mountain team at home", g, "home")
        O.p(f"priced games, the mountain team on a low road floor: {n}")
        finish(O, base_side="BASE road side")


# ------------------------------------------------------------------ S9 the campus floor while the students are gone
def s9():
    O = h.Out("s9_ncaab_the_campus_floor_while_the_students_are_gone", LT, LH)
    d1set = d1()
    n = 0
    for g in priced("ncaab", d1set):
        if g["neutral"]:
            continue
        loc = datetime.strptime(g["start"][:16], "%Y-%m-%dT%H:%M") + timedelta(hours=g["tzo"] if g["tzo"] is not None else -5)
        md = loc.strftime("%m-%d")
        side_cells(O, "BASE home side on a campus floor", g, "home")
        side_cells(O, "BASE road side on a campus floor", g, "away")
        tot_cells(O, "BASE every game", g)
        brk = md >= "12-15" or md <= "01-05"
        if brk:
            n += 1
            side_cells(O, "the HOME side, Dec 15 - Jan 5", g, "home")
            side_cells(O, "the ROAD side, Dec 15 - Jan 5", g, "away")
            tot_cells(O, "a campus game, Dec 15 - Jan 5", g)
            if "12-20" <= md <= "12-31":
                side_cells(O, "the HOME side, Dec 20 - Dec 31", g, "home")
                side_cells(O, "the ROAD side, Dec 20 - Dec 31", g, "away")
            if loc.weekday() < 5 and loc.hour < 17:
                side_cells(O, "the HOME side over the break, a weekday afternoon tip", g, "home")
            if g["sp"] is not None and abs(g["sp"]) <= 6:
                side_cells(O, "the HOME side over the break, a number inside 6", g, "home")
                side_cells(O, "the ROAD side over the break, a number inside 6", g, "away")
        elif "11-01" <= md <= "12-14":
            side_cells(O, "the HOME side, Nov 1 - Dec 14 (students in)", g, "home")
            side_cells(O, "the ROAD side, Nov 1 - Dec 14 (students in)", g, "away")
        elif "01-06" <= md <= "03-15":
            side_cells(O, "the HOME side, Jan 6 - Mar 15 (students in)", g, "home")
            side_cells(O, "the ROAD side, Jan 6 - Mar 15 (students in)", g, "away")
    O.p(f"priced D1 campus games Dec 15 - Jan 5: {n}")
    res = O.show()
    O.p("")
    for k, r in res.items():
        if "BASE" in k or "TOTAL" in k or not r or r["all"]["n"] < 60 or not r["train"] or not r["held_all"]:
            continue
        kind = k.rsplit(": ", 1)[1]
        base = ("BASE home side on a campus floor: " if "HOME" in k else "BASE road side on a campus floor: ") + kind
        b = res.get(base)
        if b:
            d = r["all"]["roi"] - b["all"]["roi"]
            if abs(d) >= 0.04 and (r["train"]["roi"] - b["train"]["roi"]) * d > 0 and (r["held_all"]["roi"] - b["held_all"]["roi"]) * d > 0:
                O.placebo(k, base, fade=d < 0)
    O.p(f"cells: {len(res)}")
    O.save()


if __name__ == "__main__":
    want = sys.argv[1:] or [f"s{i}" for i in range(1, 11)]
    for w in want:
        globals()[w]()
