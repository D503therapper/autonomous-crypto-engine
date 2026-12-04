"""12/4 daily studies - ten NEW reads (each checked against SPORTS_FINDINGS.md with seen.py first). Every cell is fixed
before the run; nothing from after the game; regular season; ESPN's close at its own juice unless it says EARLY.

THE THEME: yesterday put the card's fact pools against the price for the first time (the best win, where they got
run, leaking, comfortable wins, the last 3 there, the moral victory). Three card facts were left - the 🧭 SCHEDULE
lines that carry "the ratings back this side" (today's FDU +100 card leads with one) - plus the spots nobody had
asked the price about: a win that didn't cover, the upset victim, a schedule that aged, the island trip, the
standalone night, the goalie against this one team.

  s1   CBB      🧭 THE SOFT WINS: a team whose D1 wins came over teams that win 40% or less of their D1 games
  s2   CBB      🧭 THE TOUGH LOSSES: a team whose every D1 loss came to a winning team (60%+ between them)
  s3   CBB      🧭 THE FLOP NIGHT: a team that was a 7+ point favorite this season and came up 10+ short of it
  s4   NBA/CBB/NFL/CFB  WON AND DIDN'T COVER / LOST AND COVERED - the last game
  s5   NBA/NHL/CBB  THE SCHEDULE THAT AGED: what the teams we already played have done SINCE we played them
  s6   NFL/CFB  THE FIRST FAIR NUMBER (the paid history): the upset victim and the win that didn't cover, early
                against the close - does the early line over-react to last week?
  s7   CBB/CFB  THE ISLAND: the visitor at Hawaii, Hawaii on the mainland, the first game after the trip
  s8   NBA/NHL/CBB/NFL/CFB  THE UPSET VICTIM: lost its last game outright as a big favorite
  s9   NBA/NHL  THE STANDALONE NIGHT: one or two games on the whole card (the side and the total)
  s10  NHL      THE GOALIE AGAINST THIS ONE TEAM: tonight's starter's save % in his earlier starts against them
python results/studies/daily_1204/s_today.py [s1 ... s10]"""
import csv
import math
import os
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib  # noqa: E402
import h  # noqa: E402
import st  # noqa: E402
import y  # noqa: E402  (the 12/1 machinery: run_rows, nexts, hours, sides)

hours, sides = y.hours, y.sides
BANDS = ((100, 350, "dog +100..+350"), (-150, -101, "small fav -150..-101"), (-400, -151, "favorite -151..-400"))
_P = {}


def priced_by_id(lg):
    if lg not in _P:
        _P[lg] = {g["id"]: g for g in lib.finals(lg)}
    return _P[lg]


def walk(lg, visit, d1set=None, k=20.0, hfa=60.0):
    """Every finished game oldest first; visit(g, r, hist) is called BEFORE the game is known: r = {team: Elo now},
    hist[(season, team)] = the team's regular-season games so far (college: D1-vs-D1 only when d1set is given)."""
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


def flagged(lg, make, d1set=None):
    F = {}

    def visit(g, r, hist):
        for side, me, th in sides(g):
            x = make(g, side, me, th, r, hist)
            if x:
                F[(g["id"], side)] = x
    walk(lg, visit, d1set)
    return F


def run(tag, lg, make, d1set=None, bands=BANDS, tot=None):
    F = flagged(lg, make, d1set)
    return y.run_rows(tag, lg, lambda g, side, me, th: F.get((g["id"], side)) or (), d1set=d1set, bands=bands, tot=tot)


def line_of(lg, x, t):
    """t's closing spread in game x (negative = favored), its closing moneyline - or (None, None)."""
    p = priced_by_id(lg).get(x["id"])
    if not p:
        return None, None
    sp = p["sp"] if x["home"] == t else (-p["sp"] if p["sp"] is not None else None)
    return sp, (p["mlh"] if x["home"] == t else p["mla"])


# ------------------------------------------------------------------ S1-S3 the 🧭 schedule lines (college hoops)
SOFT, TOUGH, FAV_BY, FAV_SHORT = 0.40, 0.60, 7.0, 10.0


def sched_make(which):
    def make(g, side, me, th, r, hist):
        s = g["season"]
        a, b = hist[(s, me)], hist[(s, th)]
        if len(a) < 5 or len(b) < 5:
            return ()
        out = ["BOTH 5+ D1 games in"]

        def rec(t):
            gs = hist[(s, t)]
            return sum(1 for x in gs if mar(x, t) > 0), len(gs)

        def pooled(t, won):
            teams = {opp(x, t) for x in hist[(s, t)] if (mar(x, t) > 0) == won}
            each = [rec(o) for o in teams]
            if not each or any(n < 3 for _, n in each):
                return None
            return sum(w for w, _ in each), sum(n for _, n in each), each
        if which == "soft":
            for who, t in (("WE", me), ("ACROSS: THEY", th)):
                p = pooled(t, True)
                if not p:
                    continue
                w, n, each = p
                if w <= SOFT * n:
                    out.append(f"{who} beat only teams that win 40% or less (D1 wins, pooled)")
                    if len(each) >= 3:
                        out.append(f"{who} beat only teams that win 40% or less - 3+ teams beaten")
                    if len(each) <= 4:
                        out.append(f"{who} beat only teams that win 40% or less - the card's line (1-4 teams)")
                elif w >= 0.5 * n:
                    out.append(f"{who} beat teams that win half or more (the control)")
        if which == "tough":
            for who, t in (("WE", me), ("ACROSS: THEY", th)):
                p = pooled(t, False)
                if not p:
                    continue
                w, n, each = p
                if w >= TOUGH * n and all(x > m - x for x, m in each):
                    out.append(f"{who} lost only to winning teams (60%+ between them)")
                    tw, tn = rec(t)
                    if 2 * tw <= tn:
                        out.append(f"{who} lost only to winning teams - and sit at .500 or worse")
                    if len(each) >= 3:
                        out.append(f"{who} lost only to winning teams - 3+ such losses")
                elif w <= 0.45 * n:
                    out.append(f"{who} lost to teams that win 45% or less (the control)")
        if which == "flop":
            for who, t in (("WE", me), ("ACROSS: THEY", th)):
                short = lost = last = False
                gs = hist[(s, t)]
                for i, x in enumerate(gs):
                    sp, _ = line_of("ncaab", x, t)
                    if sp is None or sp > -FAV_BY:
                        continue
                    if mar(x, t) + sp <= -FAV_SHORT:
                        short = True
                        lost = lost or mar(x, t) < 0
                        last = last or i == len(gs) - 1
                if short:
                    out.append(f"{who} were a 7+ favorite this year and came up 10+ short")
                    if lost:
                        out.append(f"{who} LOST outright as a 7+ favorite this year")
                    if last:
                        out.append(f"{who} came up 10+ short as a 7+ favorite in the LAST game")
        return out
    return make


def s1():
    run("s1_ncaab_the_soft_wins", "ncaab", sched_make("soft"), d1set=st.d1())


def s2():
    run("s2_ncaab_the_tough_losses", "ncaab", sched_make("tough"), d1set=st.d1())


def s3():
    run("s3_ncaab_the_flop_night", "ncaab", sched_make("flop"), d1set=st.d1())


# ------------------------------------------------------------------ S4 won and didn't cover / lost and covered
def last_game(lg):
    def make(g, side, me, th, r, hist):
        out = []
        for who, t in (("WE", me), ("ACROSS: THEY", th)):
            gs = hist[(g["season"], t)]
            if not gs:
                continue
            x = gs[-1]
            sp, _ = line_of(lg, x, t)
            if sp is None:
                continue
            m = mar(x, t)
            if m == 0 or m + sp == 0:
                continue
            won, cov = m > 0, m + sp > 0
            out.append(f"{who} " + ("won and covered" if won and cov else "WON and DID NOT COVER" if won else
                                    "LOST and COVERED" if cov else "lost and did not cover") + " the last game")
            if won and not cov and sp <= -7:
                out.append(f"{who} won as a 7+ favorite and did not cover the last game")
            if not won and cov and sp >= 7:
                out.append(f"{who} lost getting 7+ and covered the last game")
        return out
    return make


def s4():
    for lg, d1set in (("nba", None), ("ncaab", st.d1()), ("nfl", None), ("ncaaf", None)):
        run(f"s4_{lg}_won_and_did_not_cover", lg, last_game(lg), d1set=d1set)


# ------------------------------------------------------------------ S5 the schedule that aged
def aged(minn, gap=0.10):
    def make(g, side, me, th, r, hist):
        s = g["season"]
        out = []
        for who, t in (("WE", me), ("ACROSS: THEY", th)):
            bw = bn = aw = an = 0
            for x in hist[(s, t)]:
                o = opp(x, t)
                for z in hist[(s, o)]:
                    if opp(z, o) == t:
                        continue
                    w = 1 if mar(z, o) > 0 else 0
                    if z["start"] < x["start"]:
                        bw, bn = bw + w, bn + 1
                    elif z["start"] > x["start"]:
                        aw, an = aw + w, an + 1
            if bn < minn or an < minn:
                continue
            d = aw / an - bw / bn
            out.append(f"{who}: the schedule is read ({minn}+ games each way)")
            if d >= gap:
                out.append(f"{who}: the teams we played win 10+ points MORE since (the schedule aged well)")
            elif d <= -gap:
                out.append(f"{who}: the teams we played win 10+ points LESS since (the schedule aged badly)")
            if d >= 2 * gap:
                out.append(f"{who}: the teams we played win 20+ points more since")
            elif d <= -2 * gap:
                out.append(f"{who}: the teams we played win 20+ points less since")
        return out
    return make


def s5():
    run("s5_nba_the_schedule_that_aged", "nba", aged(40))
    run("s5_nhl_the_schedule_that_aged", "nhl", aged(40))
    run("s5_ncaab_the_schedule_that_aged", "ncaab", aged(20), d1set=st.d1())


# ------------------------------------------------------------------ S6 football at the first fair number
def s6():
    for lg, upset in (("nfl", -200), ("ncaaf", -300)):
        O = h.Out(f"s6_{lg}_the_first_fair_number", (2020, 2022), [2023, 2024, 2025, 2026])
        allf = lib.all_finals(lg)
        P = priced_by_id(lg)
        prev, last = {}, {}
        for g in allf:
            for t in (g["home"], g["away"]):
                if (g["season"], t) in last:
                    prev[(g["id"], t)] = last[(g["season"], t)]
            if g["stype"] == "2":
                for t in (g["home"], g["away"]):
                    last[(g["season"], t)] = g
        cells = defaultdict(list)
        for g in lib.load_football(lg):
            ff, ll = lib.first_fair(g["ml"]), lib.last_look(g["all_ml"])
            if not ff or g["margin"] == 0 or g["c_mlh"] is None or g["c_mla"] is None:
                continue
            for side, me, th in sides(g):
                won = (g["margin"] > 0) == (side == "home")
                d_e, p_e = lib.side_ml(g, side, ff[1])
                c = g["c_mlh"] if side == "home" else g["c_mla"]
                pc = lib.nv(g["c_mlh"], g["c_mla"])
                pc = pc if side == "home" else 1 - pc
                row = dict(s=g["season"], won=won, de=d_e, pe=p_e, dc=lib.dec(c), pc=pc)
                tags = ["POOL every side"]
                for who, t in (("WE", me), ("ACROSS: THEY", th)):
                    x = prev.get((g["id"], t))
                    if not x:
                        continue
                    sp, ml = line_of(lg, x, t)
                    m = mar(x, t)
                    if ml is not None and ml <= upset and m < 0:
                        tags.append(f"{who} lost the last game as a {upset} or shorter favorite (the upset victim)")
                    if sp is not None and m and m + sp:
                        if m > 0 and m + sp < 0:
                            tags.append(f"{who} won and did not cover the last game")
                        if m < 0 and m + sp > 0:
                            tags.append(f"{who} lost and covered the last game")
                        if m > 0 and m + sp >= 14:
                            tags.append(f"{who} beat the number by 14+ the last game")
                        if m < 0 and m + sp <= -14:
                            tags.append(f"{who} missed the number by 14+ the last game")
                for tg in tags:
                    cells[tg].append(row)
        for lo, hi, word in ((2.0, 4.5, "dog +100..+350 at the EARLY price"), (1.667, 1.9999, "small fav -150..-101 at the EARLY price")):
            O.p(f"\n== {word}")
            for tg, rows in cells.items():
                rs = [r for r in rows if lo <= r["de"] <= hi]
                if len(rs) < 25:
                    continue
                n, w = len(rs), sum(r["won"] for r in rs)
                ex = sum(r["pe"] for r in rs)
                var = sum(r["pe"] * (1 - r["pe"]) for r in rs)
                early = sum((r["de"] - 1) if r["won"] else -1 for r in rs) / n
                close = sum((r["dc"] - 1) if r["won"] else -1 for r in rs) / n
                move = sum(r["pc"] - r["pe"] for r in rs) / n * 100

                def half(a, b):
                    x = [(r["de"] - 1) if r["won"] else -1 for r in rs if a <= r["s"] <= b]
                    return f"{sum(x) / len(x) * 100:+.1f}%/{len(x)}" if x else "-"
                O.p(f"{tg[:78]:78s} n {n:4d} won {w:4d} vs {ex:6.1f} (z {(w - ex) / math.sqrt(var):+.2f}) EARLY {early * 100:+6.1f}% "
                    f"the same sides at the CLOSE {close * 100:+6.1f}% | the close moved {move:+.1f} pts to them | "
                    f"2020-22 {half(2020, 2022)} 2023-26 {half(2023, 2026)}")
        O.save()


# ------------------------------------------------------------------ S7 the island
HAWAII = "62"


def island(lg):
    prev = st.prevs(lg)

    def flags(g, side, me, th):
        out = []
        if g["neutral"]:
            return out
        if str(g["home"]) == HAWAII:
            out.append("HAWAII at home" if side == "home" else "the VISITOR at Hawaii")
            if side == "away":
                p = prev.get((g["id"], me))
                if p and str(p["home"]) == HAWAII and hours(p, g) <= 100:
                    out.append("the visitor at Hawaii - the SECOND game of the trip there")
                else:
                    out.append("the visitor at Hawaii - the first game of the trip")
        elif str(g["away"]) == HAWAII:
            out.append("HAWAII on the mainland (a true road game)" if side == "away" else "the home team HOSTING Hawaii")
        for who, t in (("WE", me), ("ACROSS: THEY", th)):
            p = prev.get((g["id"], t))
            if p and str(p["home"]) == HAWAII and str(t) != HAWAII and not p["neutral"] and str(g["home"]) != HAWAII \
                    and hours(p, g) <= 24 * 12:
                out.append(f"{who} played AT Hawaii last game (the first game back, inside 12 days)")
            if p and str(t) == HAWAII and str(p["home"]) != HAWAII and str(g["home"]) == HAWAII and hours(p, g) <= 24 * 10:
                out.append(f"{who} are Hawaii in the first home game after a mainland trip")
        return out

    def tot(g):
        return ["at Hawaii"] if str(g["home"]) == HAWAII and not g["neutral"] else []
    return flags, tot


def s7():
    for lg, d1set in (("ncaab", st.d1()), ("ncaaf", None)):
        fl, tot = island(lg)
        y.run_rows(f"s7_{lg}_the_island", lg, fl, d1set=d1set, bands=BANDS, tot=tot)


# ------------------------------------------------------------------ S8 the upset victim
def victim(lg, cut, quick_h):
    def make(g, side, me, th, r, hist):
        out = []
        for who, t in (("WE", me), ("ACROSS: THEY", th)):
            gs = hist[(g["season"], t)]
            if not gs:
                continue
            x = gs[-1]
            _, ml = line_of(lg, x, t)
            if ml is None or ml > cut or mar(x, t) >= 0:
                continue
            out.append(f"{who} lost the last game as a {cut} or shorter favorite (the upset victim)")
            if x["home"] == t and not x.get("neutral"):
                out.append(f"{who} lost the last game at HOME as a {cut} or shorter favorite")
            if hours(x, g) <= quick_h:
                out.append(f"{who} are the upset victim and play again inside {quick_h} hours")
            if mar(x, t) <= (-3 if lg == "nhl" else -10):
                out.append(f"{who} are the upset victim and it was not close")
        return out
    return make


def s8():
    for lg, cut, quick, d1set in (("nba", -250, 53, None), ("nhl", -200, 53, None), ("ncaab", -400, 80, st.d1()),
                                  ("nfl", -250, 24 * 6, None), ("ncaaf", -400, 24 * 8, None)):
        run(f"s8_{lg}_the_upset_victim", lg, victim(lg, cut, quick), d1set=d1set)


# ------------------------------------------------------------------ S9 the standalone night
def pt_day(start):
    return (datetime.strptime(start[:16], "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc) - timedelta(hours=8)).strftime("%Y-%m-%d")


def s9():
    for lg in ("nba", "nhl"):
        n = defaultdict(int)
        for g in st.full(lg):
            if g["stype"] == "2":
                n[pt_day(g["start"])] += 1

        def flags(g, side, me, th, n=n):
            k = n[pt_day(g["start"])]
            out = []
            if k == 1:
                out.append("the ONLY game of the night")
            if k <= 2:
                out.append("a ONE- or TWO-game night")
                out.append("a one- or two-game night, the " + ("HOME side" if side == "home" else "ROAD side"))
            elif k == 3:
                out.append("a three-game night")
            return out

        def tot(g, n=n):
            k = n[pt_day(g["start"])]
            return (["the only game of the night"] if k == 1 else []) + (["a one- or two-game night"] if k <= 2 else []) + \
                (["a three-game night"] if k == 3 else [])
        y.run_rows(f"s9_{lg}_the_standalone_night", lg, flags, bands=BANDS, tot=tot)


# ------------------------------------------------------------------ S10 the goalie against this one team
def s10():
    full = {g["id"]: g for g in st.full("nhl")}
    starts = defaultdict(dict)                       # gid -> team -> (goalie, sa, ga)
    with open(os.path.join(lib.ROOT, "data", "sports", "players", "nhl.csv")) as f:
        for row in csv.DictReader(f):
            if row["role"] != "G":
                continue
            try:
                sa, ga = float(row["sa"] or 0), float(row["ga"] or 0)
            except ValueError:
                continue
            cur = starts[row["gid"]].get(row["team"])
            if cur is None or sa > cur[1]:
                starts[row["gid"]][row["team"]] = (row["player"], sa, ga)
    log = defaultdict(list)                           # goalie -> [(start, opp, sa, ga)] oldest first
    for gid, g in sorted(full.items(), key=lambda kv: kv[1]["start"]):
        for t in (g["home"], g["away"]):
            x = starts.get(gid, {}).get(str(t))
            if x and x[1] >= 10:
                log[x[0]].append((g["start"], str(opp(g, t)), x[1], x[2]))
    seen = {}
    for who, rows in log.items():
        for i, (start, o, sa, ga) in enumerate(rows):
            cut = (datetime.strptime(start[:10], "%Y-%m-%d") - timedelta(days=1100)).strftime("%Y-%m-%d")
            old = [r for r in rows[:i] if r[1] == o and r[0] >= cut]
            seen[(who, start)] = old

    def flags(g, side, me, th):
        out = []
        for who, t, o in (("OUR goalie", me, th), ("ACROSS: THEIR goalie", th, me)):
            x = starts.get(g["id"], {}).get(str(t))
            if not x:
                continue
            old = seen.get((x[0], g["start"])) or []
            if len(old) < 3:
                continue
            sa, ga = sum(r[2] for r in old), sum(r[3] for r in old)
            sv = 1 - ga / sa
            out.append(f"{who} has 3+ starts against this team (the last 3 seasons)")
            if sv >= 0.930:
                out.append(f"{who} OWNS this team: .930+ in 3+ starts against them")
                if len(old) >= 5:
                    out.append(f"{who} owns this team: .930+ in 5+ starts")
            elif sv <= 0.890:
                out.append(f"{who} gets LIT UP by this team: .890 or worse in 3+ starts")
                if len(old) >= 5:
                    out.append(f"{who} gets lit up by this team: .890 or worse in 5+ starts")
            if old[-1][3] == 0:
                out.append(f"{who} shut this team out the last time he faced them")
            elif old[-1][3] >= 5:
                out.append(f"{who} gave this team 5+ the last time he faced them")
        return out
    y.run_rows("s10_nhl_the_goalie_against_this_team", "nhl", flags, bands=BANDS)


if __name__ == "__main__":
    want = sys.argv[1:] or ["s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8", "s9", "s10"]
    for w in want:
        globals()[w]()
