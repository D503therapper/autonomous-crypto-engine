"""11/29 daily studies S1-S10 - ten questions SPORTS_FINDINGS.md has never answered (checked first with seen.py).
Every rest read so far counted DAYS (and, from 11/16, one 29-hour flag). Nobody read the HOURS between two games, the
college exam break, or a bowl game. The open question from the 11/28 sweep is S1.
What a team did before tonight (no look-ahead), ESPN's close at its own juice.  Cells fixed before the run.
  S1  NHL: THE "RESTED" DOG WHO PLAYED A DAY GAME YESTERDAY, against a favorite on a back-to-back (the max-play spot)
  S2  NHL: THE HOURS LADDER - any side by the hours since its last game, against a team with a full day off
  S3  NBA: THE "RESTED" DOG OFF A DAY GAME against a back-to-back favorite
  S4  NBA: THE HOURS LADDER
  S5  COLLEGE HOOPS: THE EXAM BREAK (8+ days off in December / January against a team that kept playing; D1)
  S6  COLLEGE HOOPS: TWO GAMES IN TWO NIGHTS ON CAMPUS (back inside 50 hours, not at an event; D1)
  S7  BOWLS: HOW THE TEAM FINISHED (its last game, its last four, its record against the other side's)
  S8  BOWLS: THE TRIP (miles from campus to the bowl, the team playing near home)
  S9  BOWLS: THE TOTAL (by its size, the layoff, both offenses)
  S10 BOWLS: THE WEEK'S LINE MOVE (the paid odds history's first fair look against the close)
python results/studies/daily_1129/s_today.py [s1 s2 s3 s4 s5 s6 s7 s8 s9 s10]"""
import os
import sys
from collections import defaultdict
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib  # noqa: E402
import h  # noqa: E402
from core import LT, LH  # noqa: E402
import sports_data as sd  # noqa: E402


def ts(iso):
    return datetime.strptime(iso[:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc).timestamp()


def hours(lg):
    """{(gid, team): hours since the team's previous game this season (any kind of game)} + the previous game."""
    prev, out, pg = {}, {}, {}
    for g in lib.all_finals(lg):
        for t in (g["home"], g["away"]):
            p = prev.get((g["season"], t))
            if p:
                out[(g["id"], t)] = (ts(g["start"]) - ts(p["start"])) / 3600.0
                pg[(g["id"], t)] = p
            prev[(g["season"], t)] = g
    return out, pg


BANDS = [(0, 22, "under 22h"), (22, 26, "22-26h"), (26, 29.01, "26-29h"), (29.01, 36, "29-36h (a day game yesterday)"),
         (36, 60, "36-60h (one full day off)"), (60, 1e9, "60h+")]


def band(x):
    for lo, hi, nm in BANDS:
        if lo <= x < hi:
            return nm


def american(g, side, key=("mlh", "mla")):
    return g[key[0]] if side == "home" else g[key[1]]


def price_cells(O, tag, g, side, won, mo=None):
    """the side at the close / ESPN's open / the paid morning look, in the dog and small-favorite bands."""
    s = g["season"]
    o = american(g, side)
    for nm, lo, hi in (("dog +100..+350", 100, 350), ("small fav -150..-101", -150, -101), ("fav past -150", -1e9, -151)):
        if lo <= o <= hi:
            O.add(f"{tag}: {nm}", s, lib.profit(won, lib.dec(o)), o)
            oo = american(g, side, ("oh", "oa"))
            if oo:
                O.add(f"{tag}: {nm} AT THE OPEN", s, lib.profit(won, lib.dec(oo)), oo)
                if g["oh"] and g["oa"]:
                    pc, po = lib.nv(g["mlh"], g["mla"]), lib.nv(g["oh"], g["oa"])
                    mv = (pc - po) if side == "home" else (po - pc)
                    O.c[f"MOVE {tag}: {nm}"].append((s, mv * 100, None))
            if mo is not None:
                m = lib.morning_side(mo, g["id"], side)
                if m:
                    O.add(f"{tag}: {nm} AT THE PAID MORNING PRICE", s, lib.profit(won, m[1]), m[0])


def clock(lg, tag, spot_only=False, ladder_only=False):
    O = h.Out(tag, LT, LH)
    hrs, pg = hours(lg)
    fin = [g for g in lib.finals(lg) if g["stype"] == "2"]
    mo = lib.nhl_morning() if lg == "nhl" else (lib.nba_morning() if lg == "nba" else None)
    n = 0
    for g in fin:
        a, b = hrs.get((g["id"], g["home"])), hrs.get((g["id"], g["away"]))
        if a is None or b is None:
            continue
        n += 1
        for side, team, opp, o, won, is_home in lib.sides(g):
            me, th = (a, b) if is_home else (b, a)
            where = "home" if is_home else "road"
            price_cells(O, "BASE every side", g, side, won, mo)
            if not ladder_only:
                if th <= 29:                                   # the other side is on a back-to-back (the engine's clock)
                    bm = band(me) if me > 29 else "29h or less (both on a back-to-back)"
                    price_cells(O, f"SPOT other side on a b2b, this side {bm}", g, side, won, mo)
                    if me > 29:
                        price_cells(O, "SPOT other side on a b2b, this side rested by the engine's clock (29h+)", g, side, won, mo)
                    if me >= 36:
                        price_cells(O, "SPOT other side on a b2b, this side 36h+ (truly rested)", g, side, won, mo)
                    if 29 < me < 36:
                        price_cells(O, f"SPOT other side on a b2b, this side 29-36h, {where}", g, side, won, mo)
                        p = pg[(g["id"], team)]
                        trav = "stayed in the same building" if p["home"] == g["home"] else "changed buildings"
                        price_cells(O, f"SPOT other side on a b2b, this side 29-36h, {trav}", g, side, won, mo)
                        price_cells(O, f"SPOT other side on a b2b, this side 29-36h, {'won' if lib.won_g(p, team) else 'lost'} the day game", g, side, won, mo)
                    for cut in (30, 32, 34, 40, 48):
                        if 29 < me <= cut:
                            price_cells(O, f"SPOT other side on a b2b, this side 29h..{cut}h", g, side, won, mo)
            if not spot_only:
                if th >= 36:                                   # against a team with a full day off
                    price_cells(O, f"LADDER vs a team 36h+ rested, this side {band(me)}", g, side, won, mo)
                    if me <= 29:
                        price_cells(O, "LADDER vs a team 36h+ rested, this side on a b2b (29h or less)", g, side, won, mo)
                    if me < 36:
                        price_cells(O, "LADDER vs a team 36h+ rested, this side under 36h", g, side, won, mo)
                    if 29 < me < 36:
                        price_cells(O, f"LADDER vs a team 36h+ rested, this side 29-36h, {where}", g, side, won, mo)
                if 29 < th < 36 and me >= 36:
                    price_cells(O, "LADDER rested 36h+ vs a team off a day game yesterday (29-36h)", g, side, won, mo)
                if lg == "nba":
                    at = lib.ats(g, side)
                    O.add("ATS BASE", g["season"], at)
                    if th >= 36:
                        O.add(f"ATS vs a team 36h+ rested, this side {band(me)}", g["season"], at)
                    if th <= 29 and me > 29:
                        O.add(f"ATS other side on a b2b, this side {band(me)}", g["season"], at)
    O.p(f"{lg}: priced regular-season games with both teams' hours: {n}")
    res = O.show()
    O.p("")
    for k, v in sorted(O.c.items()):
        if k.startswith("MOVE "):
            xs = [x[1] for x in v]
            O.p(f"{k:100s} n {len(xs):5d}  the close came {sum(xs)/len(xs):+.2f} points of win chance to this side since the open")
    O.p("")
    for k, r in res.items():
        if k.startswith(("BASE", "MOVE", "ATS BASE")) or not r or r["all"]["n"] < 40:
            continue
        base = "ATS BASE" if k.startswith("ATS") else "BASE every side: " + k.rsplit(": ", 1)[1]
        if base in res and abs(r["all"]["roi"] - res[base]["all"]["roi"]) >= 0.05:
            O.placebo(k, base, fade=r["all"]["roi"] < res[base]["all"]["roi"])
    O.p(f"cells: {len(res)}")
    O.save()


# ------------------------------------------------------------------ S5 / S6 college hoops by the hours
def hoops(tag, which):
    import sports_ncaab_roster as nr
    O = h.Out(tag, LT, LH)
    d1 = nr.d1_set(sd.load_games("ncaab")) or set()
    hrs, pg = hours("ncaab")
    fin = [g for g in lib.finals("ncaab") if g["stype"] == "2" and str(g["home"]) in d1 and str(g["away"]) in d1]
    n = 0
    for g in fin:
        a, b = hrs.get((g["id"], g["home"])), hrs.get((g["id"], g["away"]))
        if a is None or b is None:
            continue
        n += 1
        mth = g["start"][5:7]
        for side, team, opp, o, won, is_home in lib.sides(g):
            me, th = (a, b) if is_home else (b, a)
            where = "neutral" if g["neutral"] else "home" if is_home else "road"
            at = lib.ats(g, side)
            tags = ["BASE"]
            if which == "exam":
                if mth in ("12", "01"):
                    tags.append("BASE Dec-Jan")
                    for d in (8, 10, 13):
                        if me >= d * 24:
                            if th <= 5 * 24:
                                tags += [f"{d}+ days off vs a team that played inside 5 days",
                                         f"{d}+ days off vs a team that played inside 5 days, {where}"]
                            if th >= d * 24:
                                tags.append(f"both {d}+ days off")
                        if th >= d * 24 and me <= 5 * 24:
                            tags += [f"played inside 5 days vs a team {d}+ days off",
                                     f"played inside 5 days vs a team {d}+ days off, {where}"]
                    if 6 * 24 <= me < 8 * 24 and th <= 5 * 24:
                        tags.append("6-7 days off vs a team that played inside 5 days")
            else:
                if not g["neutral"]:
                    p = pg[(g["id"], team)]
                    if me <= 50:
                        moved = "its second game in the same building" if p["home"] == g["home"] else "after a trip"
                        if th >= 72:
                            tags += ["back inside 50 hours on campus vs a team 3+ days rested",
                                     f"back inside 50 hours on campus vs a team 3+ days rested, {where}",
                                     f"back inside 50 hours on campus vs a team 3+ days rested, {moved}"]
                            if me <= 29:
                                tags.append("back inside 29 hours on campus vs a team 3+ days rested")
                        if th <= 50:
                            tags.append("both back inside 50 hours on campus")
                    if th <= 50 and me >= 72:
                        tags += ["3+ days rested vs a team back inside 50 hours on campus",
                                 f"3+ days rested vs a team back inside 50 hours on campus, {where}"]
                    if 50 < me <= 74 and th >= 96:
                        tags.append("two days off vs a team 4+ days rested")
            for tg in tags:
                O.add(f"{tg}: ATS", g["season"], at)
                if 100 <= o <= 350:
                    O.add(f"{tg}: dog +100..+350", g["season"], lib.profit(won, lib.dec(o)), o)
                if -150 <= o <= -101:
                    O.add(f"{tg}: small fav -150..-101", g["season"], lib.profit(won, lib.dec(o)), o)
                if o < -150:
                    O.add(f"{tg}: fav past -150", g["season"], lib.profit(won, lib.dec(o)), o)
        if which == "exam" and mth in ("12", "01"):
            for nm, c in (("BASE Dec-Jan", True), ("both 8+ days off", a >= 192 and b >= 192),
                          ("one side 8+ days off, the other inside 5 days", (a >= 192 and b <= 120) or (b >= 192 and a <= 120)),
                          ("either side 10+ days off", a >= 240 or b >= 240)):
                if c:
                    O.add(f"TOTAL {nm}: over", g["season"], lib.tot_profit(g, True))
                    O.add(f"TOTAL {nm}: under", g["season"], lib.tot_profit(g, False))
    O.p(f"college hoops D1 games with both teams' hours: {n}")
    finish(O, base="BASE Dec-Jan" if which == "exam" else "BASE")


def finish(O, minn=40, gap=0.05, base="BASE"):
    res = O.show()
    O.p("")
    for k, r in res.items():
        if k.startswith("BASE") or k.startswith("TOTAL BASE") or not r or r["all"]["n"] < minn:
            continue
        kind = k.rsplit(": ", 1)[1]
        bk = (f"TOTAL {base}" if k.startswith("TOTAL") else base) + ": " + kind
        if bk not in res:
            bk = ("TOTAL BASE" if k.startswith("TOTAL") else "BASE") + ": " + kind
        if bk in res and abs(r["all"]["roi"] - res[bk]["all"]["roi"]) >= gap:
            O.placebo(k, bk, fade=r["all"]["roi"] < res[bk]["all"]["roi"])
    O.p(f"cells: {len(res)}")
    O.save()


# ------------------------------------------------------------------ S7-S10 the bowls
BT, BH = (2018, 2021), [2022, 2023, 2024, 2025]


def bowl_rows():
    """Every priced postseason FBS game (bowls + the playoff) with what each team's regular season said."""
    allf = lib.all_finals("ncaaf")
    fin = lib.finals("ncaaf")
    tl = defaultdict(list)
    for g in allf:
        if g["stype"] == "2":
            for t in (g["home"], g["away"]):
                tl[(g["season"], t)].append(g)
    co = lib.coords("ncaaf")
    hc = lib.home_coords("ncaaf", [g for g in allf if g["stype"] == "2"], co)
    rows = []
    for g in fin:
        if g["stype"] != "3":
            continue
        info = {}
        for t in (g["home"], g["away"]):
            reg = tl.get((g["season"], t)) or []
            if len(reg) < 8:
                break
            w = sum(lib.won_g(x, t) for x in reg)
            l4 = sum(lib.won_g(x, t) for x in reg[-4:])
            last = reg[-1]
            pf = sum(x["hs"] if x["home"] == t else x["as"] for x in reg) / len(reg)
            pa = sum(x["as"] if x["home"] == t else x["hs"] for x in reg) / len(reg)
            mi = None
            if co.get(g["id"]) and hc.get((g["season"], t)):
                mi = lib.miles(co[g["id"]], hc[(g["season"], t)])
            info[t] = dict(w=w, n=len(reg), l4=l4, won_last=lib.won_g(last, t),
                           title_loss=(last["start"][5:7] == "12" and not lib.won_g(last, t)),
                           layoff=(ts(g["start"]) - ts(last["start"])) / 86400.0, pf=pf, pa=pa, miles=mi,
                           margin_last=lib.margin_g(last, t))
        else:
            rows.append((g, info))
    return rows


def bowl_side(O, tags, g, side, won, o):
    at = lib.ats(g, side)
    for tg in ["BASE"] + tags:
        O.add(f"{tg}: ATS", g["season"], at)
        if 100 <= o <= 350:
            O.add(f"{tg}: dog +100..+350", g["season"], lib.profit(won, lib.dec(o)), o)
        if o < 0:
            O.add(f"{tg}: any favorite", g["season"], lib.profit(won, lib.dec(o)), o)


def s7():
    O = h.Out("s7_bowls_how_the_team_finished", BT, BH)
    rows = bowl_rows()
    O.p(f"priced postseason games with both regular seasons on file: {len(rows)}")
    for g, info in rows:
        for side, team, opp, o, won, _ in lib.sides(g):
            me, th = info[team], info[opp]
            t = []
            t.append("won its last game" if me["won_last"] else "lost its last game")
            if me["won_last"] and not th["won_last"]:
                t.append("won its last game vs a team that lost its last")
            if not me["won_last"] and th["won_last"]:
                t.append("lost its last game vs a team that won its last")
            if me["l4"] <= 1:
                t.append("won 1 or none of its last 4")
            if me["l4"] == 4:
                t.append("won its last 4")
            if me["l4"] - th["l4"] >= 2:
                t.append("2+ more wins in the last 4 than the other side")
            if th["l4"] - me["l4"] >= 2:
                t.append("2+ fewer wins in the last 4 than the other side")
            if me["title_loss"]:
                t.append("lost on championship weekend")
            if me["margin_last"] <= -17:
                t.append("lost its last game by 17+")
            if me["w"] <= me["n"] / 2 + 0.5:
                t.append("a .500 team (6-6 / 7-6 / 5-7)")
            if me["w"] >= 10:
                t.append("10+ wins")
            if me["w"] - th["w"] >= 2:
                t.append("2+ more wins than the other side")
            if th["w"] - me["w"] >= 2:
                t.append("2+ fewer wins than the other side")
            if th["w"] - me["w"] >= 2 and o < 0:
                t.append("FAVORED with 2+ fewer wins (the big-league team)")
            if me["w"] - th["w"] >= 2 and o > 0:
                t.append("THE DOG with 2+ more wins (the small-league team)")
            bowl_side(O, t, g, side, won, o)
    finish(O, minn=30, gap=0.08)


def s8():
    O = h.Out("s8_bowls_the_trip", BT, BH)
    rows = bowl_rows()
    k = 0
    for g, info in rows:
        if any(info[t]["miles"] is None for t in info):
            continue
        k += 1
        for side, team, opp, o, won, _ in lib.sides(g):
            me, th = info[team]["miles"], info[opp]["miles"]
            t = []
            if me <= 250:
                t.append("inside 250 miles of campus")
            if me <= 250 and th >= 750:
                t.append("inside 250 miles vs a team 750+ away")
            if me >= 1500:
                t.append("1,500+ miles from campus")
            if th - me >= 500:
                t.append("500+ miles closer than the other side")
            if me - th >= 500:
                t.append("500+ miles farther than the other side")
            if th - me >= 1000:
                t.append("1,000+ miles closer than the other side")
            if me - th >= 1000:
                t.append("1,000+ miles farther than the other side")
            if not g["neutral"]:
                t.append("on a campus (the playoff's home games): " + ("home" if side == "home" else "road"))
            bowl_side(O, t, g, side, won, o)
    O.p(f"priced postseason games with both trips measured: {k}")
    finish(O, minn=30, gap=0.08)


def s9():
    O = h.Out("s9_bowls_the_total", BT, BH)
    rows = bowl_rows()
    for g, info in rows:
        a, b = info[g["home"]], info[g["away"]]
        if g["total"] is None:
            continue
        lay = min(a["layoff"], b["layoff"])
        both = a["pf"] + b["pf"]
        allow = a["pa"] + b["pa"]
        exp = (a["pf"] + b["pa"] + b["pf"] + a["pa"]) / 2
        early = g["start"][5:7] == "12" and g["start"][5:10] < "12-25"
        cs = [("BASE", True), ("total under 50", g["total"] < 50), ("total 50-59.5", 50 <= g["total"] < 60),
              ("total 60+", g["total"] >= 60), ("layoff under 21 days", lay < 21), ("layoff 21-27 days", 21 <= lay < 28),
              ("layoff 28+ days", lay >= 28), ("the two offenses score 65+ a game between them", both >= 65),
              ("the two offenses score under 55 between them", both < 55),
              ("the two defenses allow under 45 between them", allow < 45),
              ("the two defenses allow 55+ between them", allow >= 55),
              ("the season scoring says 4+ OVER the number", exp - g["total"] >= 4),
              ("the season scoring says 4+ UNDER the number", g["total"] - exp >= 4),
              ("December bowls before Christmas", early), ("Christmas on (the big bowls, the playoff)", not early),
              ("a spread of 10+", g["sp"] is not None and abs(g["sp"]) >= 10),
              ("a spread of 3 or less", g["sp"] is not None and abs(g["sp"]) <= 3)]
        for nm, c in cs:
            if c:
                O.add(f"TOTAL {nm}: over", g["season"], lib.tot_profit(g, True))
                O.add(f"TOTAL {nm}: under", g["season"], lib.tot_profit(g, False))
    finish(O, minn=30, gap=0.08)


def s10():
    T, H = (2020, 2022), [2023, 2024, 2025]
    O = h.Out("s10_bowls_the_week_line_move", T, H)
    fb = lib.load_football("ncaaf")
    fin = {g["id"]: g for g in lib.finals("ncaaf")}
    n = 0
    for x in fb:
        g = fin.get(x["id"])
        if not g or g["stype"] != "3" or not x["ml"]:
            continue
        first = x["ml"][0]                 # the oldest FAIR look inside 8 days
        if first[0] < 2.0:
            continue
        n += 1
        _, _, p0 = lib.ml_med(first[1])
        pc = lib.nv(g["mlh"], g["mla"])
        for side, team, opp, o, won, is_home in lib.sides(g):
            mv = ((pc - p0) if is_home else (p0 - pc)) * 100
            d0 = lib.side_ml(g, side, first[1])[0]
            o0 = lib.american(d0)
            t = ["BASE"]
            if mv >= 3:
                t.append("the price came 3+ points to it in the last week")
            if mv >= 6:
                t.append("the price came 6+ points to it in the last week")
            if mv <= -3:
                t.append("the price left it 3+ points in the last week")
            if mv <= -6:
                t.append("the price left it 6+ points in the last week")
            if abs(mv) < 1.5:
                t.append("the price sat still (under 1.5)")
            at = lib.ats(g, side)
            for tg in t:
                O.add(f"{tg}: ATS at the close", g["season"], at)
                O.add(f"{tg}: moneyline at the close (any price)", g["season"], lib.profit(won, lib.dec(o)), o)
                O.add(f"{tg}: moneyline AT THE FIRST FAIR LOOK (any price)", g["season"], lib.profit(won, d0), o0)
                if 100 <= o <= 350:
                    O.add(f"{tg}: dog +100..+350 at the close", g["season"], lib.profit(won, lib.dec(o)), o)
    O.p(f"postseason games with a fair look 2+ days out in the paid history: {n}")
    res = O.show()
    O.p(f"cells: {len(res)}")
    O.save()


RUN = {"s1": lambda: clock("nhl", "s1_nhl_rested_dog_off_a_day_game", spot_only=True),
       "s2": lambda: clock("nhl", "s2_nhl_the_hours_ladder", ladder_only=True),
       "s3": lambda: clock("nba", "s3_nba_rested_dog_off_a_day_game", spot_only=True),
       "s4": lambda: clock("nba", "s4_nba_the_hours_ladder", ladder_only=True),
       "s5": lambda: hoops("s5_ncaab_the_exam_break", "exam"),
       "s6": lambda: hoops("s6_ncaab_two_nights_on_campus", "campus"),
       "s7": s7, "s8": s8, "s9": s9, "s10": s10}

if __name__ == "__main__":
    for k in (sys.argv[1:] or list(RUN)):
        print(f"\n######## {k}")
        RUN[k]()
