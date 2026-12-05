"""12/5 daily studies - ten NEW reads (each checked against SPORTS_FINDINGS.md with seen.py first). Every cell is fixed
before the run; nothing from after the game; regular season; ESPN's close at its own juice unless it says EARLY.

THE THEME: who was on the floor / in the net the LAST time out and what the building is worth - the reads the
12/1-12/2 studies opened (the man who sat) one step on - plus the calendar spot on today's board (four of the six
plays are league games played before New Year) and the reads nobody had asked the price about.

  s1   CBB          THE DECEMBER LEAGUE GAME: last season's league mates meeting before Jan 1 (side, spread, total)
  s2   NBA/NHL/CBB  THE SHORT NIGHT: a top-3 minutes man PLAYED the last game at 60% or less of his usual minutes
  s3   NBA/CBB      THE RETURN: a top-3 minutes man played the last game after missing 2+ straight
  s4   NBA/NHL/CBB  THE BUILDING: a team's own home edge over the two seasons before this one
  s5   NHL          THE GOALIE OFF HIS OWN SHUTOUT / HIS OWN 5+ NIGHT (tonight's starter's last start)
  s6   NFL          AFC AGAINST NFC (the close and the paid history's first fair number)
  s7   ALL FIVE     THE GAME AFTER FACING THE BEST: the last game was against a top-tenth team (football: also at the
                    first fair number)
  s8   CBB/NBA/NHL  WHERE THE FAVORITE LOST ITS LAST: at home, on the road, on a neutral floor; how long ago
  s9   NBA/CBB      THE STAR'S QUIET NIGHT: the top scorer played his minutes and scored 40% or less of his average
  s10  NBA/CBB/NFL  THE NIGHT THE DEFENSE BROKE: the last game was the most points allowed of the season, 10+ games in
python results/studies/daily_1205/s_today.py [s1 ... s10]"""
import csv
import math
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib  # noqa: E402
import h  # noqa: E402
import st  # noqa: E402
import sf  # noqa: E402
import y  # noqa: E402  (the 12/1 machinery: run_rows, hours, sides)
from core import LT, LH, BT, BH  # noqa: E402

hours, sides = y.hours, y.sides
BANDS = ((100, 350, "dog +100..+350"), (-150, -101, "small fav -150..-101"), (-400, -151, "favorite -151..-400"))
_P = {}


def priced_by_id(lg):
    if lg not in _P:
        _P[lg] = {g["id"]: g for g in lib.finals(lg)}
    return _P[lg]


def walk(lg, visit, d1set=None, k=20.0, hfa=60.0, every=None):
    """Every finished game oldest first; visit(g, r, hist) is called BEFORE the game is known: r = {team: Elo now},
    hist[(season, team)] = the team's regular-season games so far (college: D1-vs-D1 only when d1set is given).
    every(g): called for every game after it is rated (the building / the league-mate tables)."""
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
            if every:
                every(g)


def mar(g, t):
    return (g["hs"] - g["as"]) if g["home"] == t else (g["as"] - g["hs"])


def opp(g, t):
    return g["away"] if g["home"] == t else g["home"]


def flagged(lg, make, d1set=None, every=None):
    F = {}

    def visit(g, r, hist):
        for side, me, th in sides(g):
            x = make(g, side, me, th, r, hist)
            if x:
                F[(g["id"], side)] = x
    walk(lg, visit, d1set, every=every)
    return F


def run(tag, lg, make, d1set=None, bands=BANDS, tot=None, every=None, box=False):
    F = flagged(lg, make, d1set, every=every)
    if box:
        sf.LT, sf.LH = BT, BH                        # (the box seasons: train 2021-23 / held 2024-26)
    try:
        return y.run_rows(tag, lg, lambda g, side, me, th: F.get((g["id"], side)) or (), d1set=d1set, bands=bands,
                          tot=tot, **({"train": BT, "held": BH} if box else {}))
    finally:
        sf.LT, sf.LH = LT, LH


def where(g, t):
    return "neutral" if g.get("neutral") else ("home" if g["home"] == t else "road")


# ------------------------------------------------------------------ S1 the December league game (college hoops)
def s1():
    d1set = st.d1()
    mates = defaultdict(set)                       # season -> pairs that met Jan 10 - Mar 8 of the season BEFORE it
    for g in st.full("ncaab"):
        d = g["start"][5:10]
        if g["stype"] == "2" and not g["neutral"] and "01-10" <= d <= "03-08":
            mates[g["season"] + 1].add(frozenset((g["home"], g["away"])))

    def league(g):
        return frozenset((g["home"], g["away"])) in mates.get(g["season"], ())

    def make(g, side, me, th, r, hist):
        mth = g["start"][5:7]
        if mth not in ("11", "12") or g["neutral"] or not mates.get(g["season"]):
            return ()
        w = "at home" if side == "home" else "on the road"
        if league(g):
            out = ["LEAGUE GAME before Jan 1 (last season's league mates, a true home floor)", f"league game before Jan 1, {w}"]
            if mth == "12":
                out.append(f"league game in December, {w}")
            n = len(hist[(g["season"], me)])
            if n >= 5 and len(hist[(g["season"], th)]) >= 5:
                out.append(f"league game before Jan 1, both 5+ D1 games in, {w}")
            return out
        return [f"CONTROL non-league game Nov-Dec, {w}"]

    def tot(g):
        if g["start"][5:7] in ("11", "12") and not g["neutral"] and mates.get(g["season"]):
            return ["league game before Jan 1"] if league(g) else ["CONTROL non-league game Nov-Dec"]
        return ()
    run("s1_ncaab_the_december_league_game", "ncaab", make, d1set, tot=tot)


# ------------------------------------------------------------------ the men (S2, S3, S9): one pass over the boxes
def men(lg, min_games, share=0.5):
    """{(gid, team): dict} BEFORE the game: top3 = the three men with the most minutes a game this season (each in
    `share` of the team's boxed games), avg minutes / points, what each did in the team's LAST boxed game, how many
    straight boxed games he missed before it, the top scorer."""
    rows = lib.box_rows(lg)
    out = {}
    logs = defaultdict(list)                        # (season, team) -> [{pid: (minutes, points)}] oldest first
    for g in st.full(lg):
        bx = rows.get(g["id"])
        for t in (g["home"], g["away"]):
            k = (g["season"], t)
            lg_ = logs[k]
            if len(lg_) >= min_games:
                tot = defaultdict(lambda: [0, 0.0, 0.0])
                for gm in lg_:
                    for p, (m, pts) in gm.items():
                        x = tot[p]
                        x[0] += 1
                        x[1] += m
                        x[2] += pts
                reg = [p for p in tot if tot[p][0] >= share * len(lg_)]
                top3 = sorted(reg, key=lambda p: -tot[p][1] / tot[p][0])[:3]
                if len(top3) == 3:
                    last = lg_[-1]
                    info = {}
                    for p in top3:
                        miss = 0
                        for gm in reversed(lg_[:-1]):
                            if p in gm:
                                break
                            miss += 1
                        info[p] = dict(avg=tot[p][1] / tot[p][0], ppg=tot[p][2] / tot[p][0], last=last.get(p),
                                       missed_before=miss, seen_before=any(p in gm for gm in lg_[:-1]))
                    sc = max(reg, key=lambda p: tot[p][2] / tot[p][0])
                    out[(g["id"], t)] = dict(top3=info, scorer=dict(avg=tot[sc][1] / tot[sc][0], ppg=tot[sc][2] / tot[sc][0],
                                                                    last=last.get(sc)), n=len(lg_))
            if g["stype"] != "2":
                continue
            played = {}
            for r in (bx or {}).get(str(t), []):
                if lg == "nhl":
                    if (r.get("group") or "").lower().startswith("goal") or (r.get("pos") or "") == "G":
                        continue
                    m = lib.toi(r["st"].get("timeOnIce")) or 0.0
                    pts = float(r["st"].get("goals") or 0) + float(r["st"].get("assists") or 0)
                else:
                    try:
                        m = float(r["st"].get("minutes") or 0)
                        pts = float(r["st"].get("points") or 0)
                    except (TypeError, ValueError):
                        m, pts = 0.0, 0.0
                if m > 0:
                    played[r["pid"]] = (m, pts)
            if len(played) >= 5:
                lg_.append(played)
    return out


def last_game(hist, g, t, days):
    gs = hist[(g["season"], t)]
    if not gs or hours(gs[-1], g) > days * 24 + 6:
        return None
    return gs[-1]


def s2():
    for lg, mn, blow, days, d1set, box in (("nba", 8, 20, 5, None, False), ("nhl", 10, 4, 5, None, True),
                                           ("ncaab", 5, 20, 8, "d1", True)):
        d1 = st.d1() if d1set else None
        M = men(lg, mn)

        def make(g, side, me, th, r, hist, M=M, blow=blow, days=days):
            out = []
            for who, t in (("WE", me), ("ACROSS: THEY", th)):
                x, p = M.get((g["id"], t)), last_game(hist, g, t, days)
                if not x or not p:
                    continue
                t3 = x["top3"]
                if any(v["last"] is None for v in t3.values()):
                    continue                              # a man who SAT the last game is the 12/2 cell - not this one
                short = [v for v in t3.values() if v["last"][0] <= 0.6 * v["avg"]]
                big = abs(mar(p, t)) >= blow
                if not short:
                    out.append(f"{who} CONTROL all three top-minutes men played their minutes last game")
                elif big:
                    out.append(f"{who} a top-3 man had a short night last game - a blowout (rest, not news)")
                else:
                    out.append(f"{who} SHORT NIGHT: a top-3 minutes man played 60% or less of his minutes last game, no blowout")
                    out.append(f"{who} short night, the team {'won' if mar(p, t) > 0 else 'lost'} that game")
                    if hours(p, g) <= 54:
                        out.append(f"{who} short night, playing again inside 2 days")
                    if min(v["last"][0] / v["avg"] for v in short) <= 0.35:
                        out.append(f"{who} VERY short night: 35% or less of his minutes (left the game)")
            return out
        run(f"s2_{lg}_the_short_night", lg, make, d1, box=box)


def s3():
    for lg, mn, days, d1set, box in (("nba", 10, 5, None, False), ("ncaab", 6, 8, "d1", True)):
        d1 = st.d1() if d1set else None
        M = men(lg, mn, share=0.4)

        def make(g, side, me, th, r, hist, M=M, days=days):
            out = []
            for who, t in (("WE", me), ("ACROSS: THEY", th)):
                x, p = M.get((g["id"], t)), last_game(hist, g, t, days)
                if not x or not p:
                    continue
                back = [v for v in x["top3"].values() if v["last"] is not None and v["seen_before"] and v["missed_before"] >= 2]
                if back:
                    out.append(f"{who} THE RETURN: a top-3 minutes man played the last game after missing 2+ straight")
                    if max(v["missed_before"] for v in back) >= 5:
                        out.append(f"{who} the return after 5+ missed")
                    out.append(f"{who} the return, the team {'won' if mar(p, t) > 0 else 'lost'} the game he came back in")
                    if any(v["last"][0] <= 0.75 * v["avg"] for v in back):
                        out.append(f"{who} the return on a minutes limit (75% or less of his usual)")
            return out
        run(f"s3_{lg}_the_return", lg, make, d1, box=box)


def s9():
    for lg, mn, days, d1set, box in (("nba", 8, 5, None, False), ("ncaab", 5, 8, "d1", True)):
        d1 = st.d1() if d1set else None
        M = men(lg, mn, share=0.6)

        def make(g, side, me, th, r, hist, M=M, days=days):
            out = []
            for who, t in (("WE", me), ("ACROSS: THEY", th)):
                x, p = M.get((g["id"], t)), last_game(hist, g, t, days)
                if not x or not p:
                    continue
                sc = x["scorer"]
                if sc["last"] is None or sc["ppg"] < 12 or sc["last"][0] < 0.75 * sc["avg"]:
                    continue
                if sc["last"][1] <= 0.4 * sc["ppg"]:
                    out.append(f"{who} QUIET NIGHT: the top scorer (12+ a game) played his minutes and scored 40% or less of his average")
                    out.append(f"{who} quiet night, the team {'won' if mar(p, t) > 0 else 'lost'} that game")
                elif sc["last"][1] >= 0.8 * sc["ppg"]:
                    out.append(f"{who} CONTROL the top scorer scored 80%+ of his average last game")
            return out
        run(f"s9_{lg}_the_stars_quiet_night", lg, make, d1, box=box)


# ------------------------------------------------------------------ S4 the building
def s4():
    for lg, need, d1set in (("nba", 25, None), ("nhl", 25, None), ("ncaab", 12, "d1")):
        d1 = st.d1() if d1set else None
        sums = defaultdict(lambda: [0.0, 0, 0.0, 0])        # (season, team) -> home margin sum, n, road margin sum, n
        rank = {}

        def every(g, sums=sums):
            if g["neutral"]:
                return
            a, b = sums[(g["season"], g["home"])], sums[(g["season"], g["away"])]
            a[0] += g["hs"] - g["as"]
            a[1] += 1
            b[2] += g["as"] - g["hs"]
            b[3] += 1

        def edges(s, sums=sums, need=need, rank=rank):
            if s not in rank:
                e = {}
                for t in {k[1] for k in sums if k[0] in (s - 1, s - 2)}:
                    x = [sums.get((s - 1, t)), sums.get((s - 2, t))]
                    hm = sum(v[0] for v in x if v)
                    hn = sum(v[1] for v in x if v)
                    rm = sum(v[2] for v in x if v)
                    rn = sum(v[3] for v in x if v)
                    if hn >= need and rn >= need:
                        e[t] = (hm / hn - rm / rn) / 2
                vals = sorted(e.values())
                rank[s] = ({t: sum(1 for v in vals if v <= x) / len(vals) for t, x in e.items()} if len(vals) >= 20 else {})
            return rank[s]

        def make(g, side, me, th, r, hist):
            if g["neutral"]:
                return ()
            rk = edges(g["season"])
            host = me if side == "home" else th
            q = rk.get(host)
            if q is None:
                return ()
            w = "the HOME team" if side == "home" else "the VISITOR"
            out = [f"RANKED {w} (the building has two seasons on file)"]
            if q >= 0.8:
                out.append(f"{w} in a STRONG building (the top fifth home edge of the two seasons before)")
            if q >= 0.9:
                out.append(f"{w} in a top-tenth building")
            if q <= 0.2:
                out.append(f"{w} in a WEAK building (the bottom fifth home edge of the two seasons before)")
            if q <= 0.1:
                out.append(f"{w} in a bottom-tenth building")
            return out
        run(f"s4_{lg}_the_building", lg, make, d1, every=every)


# ------------------------------------------------------------------ S5 the goalie off his own shutout / 5+ night
def s5():
    full = {g["id"]: g for g in st.full("nhl")}
    starts = defaultdict(dict)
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
    log = defaultdict(list)
    for gid, g in sorted(full.items(), key=lambda kv: kv[1]["start"]):
        for t in (g["home"], g["away"]):
            x = starts.get(gid, {}).get(str(t))
            if x and x[1] >= 10:
                log[(g["season"], x[0])].append((g["start"], x[1], x[2]))
    prev = {}
    for (s, who), rows in log.items():
        for i in range(1, len(rows)):
            prev[(who, rows[i][0])] = rows[i - 1]

    def flags(g, side, me, th):
        out = []
        for who, t in (("OUR goalie", me), ("ACROSS: THEIR goalie", th)):
            x = starts.get(g["id"], {}).get(str(t))
            p = x and prev.get((x[0], g["start"]))
            if not p or (st.ts(g["start"]) - st.ts(p[0])) / 86400 > 12:
                continue
            if p[2] == 0 and p[1] >= 15:
                out.append(f"{who} is off his own SHUTOUT (his last start, inside 12 days)")
                if p[1] >= 30:
                    out.append(f"{who} is off a 30+ save shutout")
            elif p[2] >= 5:
                out.append(f"{who} gave up 5+ in his last start")
                if p[2] >= 6:
                    out.append(f"{who} gave up 6+ in his last start")
            elif p[2] <= 2:
                out.append(f"{who} CONTROL gave up 1-2 in his last start")
        return out
    y.run_rows("s5_nhl_the_goalie_off_his_own_shutout", "nhl", flags, bands=BANDS)


# ------------------------------------------------------------------ football at the first fair number (S6, S7)
def football_early(tag, lg, tagger):
    """tagger(g, side, me, th) -> [names] on the game-file game; each cell at the paid history's FIRST FAIR number
    (1.5-7.5 days out, after both teams' last games), the same sides at the close, and how far the close moved."""
    O = h.Out(tag, (2020, 2022), [2023, 2024, 2025, 2026])
    cells = defaultdict(list)
    for g in lib.load_football(lg):
        ff = lib.first_fair(g["ml"])
        if not ff or g["margin"] == 0 or g["c_mlh"] is None or g["c_mla"] is None:
            continue
        for side, me, th in sides(g):
            won = (g["margin"] > 0) == (side == "home")
            d_e, p_e = lib.side_ml(g, side, ff[1])
            c = g["c_mlh"] if side == "home" else g["c_mla"]
            pc = lib.nv(g["c_mlh"], g["c_mla"])
            pc = pc if side == "home" else 1 - pc
            row = dict(s=g["season"], won=won, de=d_e, pe=p_e, dc=lib.dec(c), pc=pc)
            for tg in ["POOL every side"] + list(tagger(g, side, me, th) or ()):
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
                f"train {half(2020, 2022)} held {half(2023, 2026)}")
    O.save()


AFC = {"Bills", "Dolphins", "Patriots", "Jets", "Ravens", "Bengals", "Browns", "Steelers", "Texans", "Colts", "Jaguars",
       "Titans", "Broncos", "Chiefs", "Raiders", "Chargers"}


def s6():
    names = {}
    for g in st.full("nfl"):
        names[g["home"]], names[g["away"]] = g["hn"], g["an"]

    def conf(t):
        n = names.get(t) or ""
        return "AFC" if any(n.endswith(x) for x in AFC) else "NFC"

    def cross(g):
        return conf(g["home"]) != conf(g["away"])

    def make(g, side, me, th, r=None, hist=None):
        if g.get("neutral"):
            return ()
        w = "at home" if side == "home" else "on the road"
        if not cross(g):
            return [f"CONTROL same-conference game, {w}"]
        return ["CROSS-CONFERENCE game (AFC against NFC)", f"cross-conference, {w}", f"the {conf(me)} team in a cross-conference game",
                f"the {conf(me)} team {w} against the {conf(th)}"]

    def tot(g):
        return () if g.get("neutral") else (["cross-conference game"] if cross(g) else ["CONTROL same-conference game"])
    run("s6_nfl_afc_against_nfc", "nfl", make, tot=tot)
    football_early("s6_nfl_afc_against_nfc_first_fair", "nfl", lambda g, side, me, th: make(g, side, me, th))


# ------------------------------------------------------------------ S7 the game after facing the best
def s7():
    for lg, days, d1set in (("nba", 4, None), ("nhl", 4, None), ("ncaab", 8, "d1"), ("nfl", 10, None), ("ncaaf", 10, None)):
        d1 = st.d1() if d1set else None
        best = {}                                   # (gid, team) -> its opponent was a top-tenth team that day
        thr = {}

        def cut(g, r, hist, thr=thr):
            k = (g["season"], g["start"][:10])
            if k not in thr:
                v = sorted(r[t] for (s, t) in hist if s == g["season"] and len(hist[(s, t)]) >= 3)
                thr[k] = v[int(0.9 * len(v))] if len(v) >= 20 else None
            return thr[k]

        def make(g, side, me, th, r, hist, best=best, days=days):
            c = cut(g, r, hist)
            if c is None:
                return ()
            best[(g["id"], me)] = r[th] >= c
            p = last_game(hist, g, me, days)
            q = last_game(hist, g, th, days)
            out = []
            for who, x, t, o in (("WE", p, me, th), ("ACROSS: THEY", q, th, me)):
                if x is None or not best.get((x["id"], t)) or r[o] >= c:
                    continue
                out.append(f"{who} just FACED A TOP-TENTH TEAM (the last game), tonight's opponent is not one")
                out.append(f"{who} just faced a top-tenth team and {'WON' if mar(x, t) > 0 else 'LOST'}")
                if mar(x, t) < 0 and abs(mar(x, t)) >= {"nba": 15, "nhl": 3, "ncaab": 15, "nfl": 14, "ncaaf": 17}[lg]:
                    out.append(f"{who} just got run by a top-tenth team")
                if where(x, t) == "road":
                    out.append(f"{who} just faced a top-tenth team ON THE ROAD")
            return out
        marks = {}

        def keep(g, side, me, th, r, hist, marks=marks):
            x = make(g, side, me, th, r, hist)
            marks[(g["id"], side)] = x
            return x
        run(f"s7_{lg}_the_game_after_facing_the_best", lg, keep, d1)
        if lg in ("nfl", "ncaaf"):
            football_early(f"s7_{lg}_after_facing_the_best_first_fair", lg, lambda g, side, me, th: marks.get((g["id"], side)))


# ------------------------------------------------------------------ S8 where the favorite lost its last
def s8():
    for lg, days, d1set in (("ncaab", 8, "d1"), ("nba", 5, None), ("nhl", 5, None)):
        d1 = st.d1() if d1set else None
        big = {"ncaab": 10, "nba": 12, "nhl": 3}[lg]

        def make(g, side, me, th, r, hist, days=days, big=big):
            x = last_game(hist, g, th, days)
            if x is None:
                return ()
            if mar(x, th) > 0:
                return ["CONTROL facing a team that WON its last game"]
            w = where(x, th)
            out = ["FACING a team that LOST its last game", f"facing a team that lost its last game {'AT HOME' if w == 'home' else 'ON THE ROAD' if w == 'road' else 'on a NEUTRAL floor'}"]
            hrs = hours(x, g)
            out.append("facing a team that lost its last inside 3 days" if hrs <= 78 else "facing a team that lost its last 4+ days ago")
            out.append(f"facing a team that lost its last by {big}+" if -mar(x, th) >= big else f"facing a team that lost its last by under {big}")
            if w == "home" and where(g, th) == "home":
                out.append("facing a HOME team that lost its last game at home")
            if w == "road" and where(g, th) == "home":
                out.append("facing a HOME team back from a road loss")
            if w == "home" and where(g, th) == "road":
                out.append("facing a ROAD team that lost its last game at home")
            return out
        run(f"s8_{lg}_where_the_favorite_lost_its_last", lg, make, d1)


# ------------------------------------------------------------------ S10 the night the defense broke
def s10():
    for lg, minn, days, d1set in (("nba", 10, 4, None), ("ncaab", 10, 6, "d1"), ("nfl", 8, 10, None)):
        d1 = st.d1() if d1set else None

        def state(hist, g, t, minn=minn, days=days):
            gs = hist[(g["season"], t)]
            if len(gs) < minn + 1 or hours(gs[-1], g) > days * 24 + 6:
                return None
            al = [(x["as"] if x["home"] == t else x["hs"]) for x in gs]
            if al[-1] > max(al[:-1]):
                return "worst"
            if al[-1] < min(al[:-1]):
                return "best"
            return "plain"

        def make(g, side, me, th, r, hist):
            a, b = state(hist, g, me), state(hist, g, th)
            out = []
            w = "at home" if side == "home" else "on the road"
            if a == "worst":
                out += ["off the MOST points it allowed all season (the last game)", f"off its worst defensive night, {w}",
                        f"off its worst defensive night, it {'won' if mar(hist[(g['season'], me)][-1], me) > 0 else 'lost'} that game"]
            if a == "best":
                out.append("off the FEWEST points it allowed all season (the last game)")
            if a == "plain":
                out.append("CONTROL an ordinary defensive night last game")
            if b == "worst" and a != "worst":
                out.append("ACROSS: facing a team off its worst defensive night of the season")
            if b == "best" and a != "best":
                out.append("ACROSS: facing a team off its best defensive night of the season")
            return out
        T = {}

        def keep(g, side, me, th, r, hist, T=T):
            T[(g["id"], side)] = (state(hist, g, me), state(hist, g, th))
            return make(g, side, me, th, r, hist)

        def tot(g, T=T):
            x = T.get((g["id"], "home"))
            if not x:
                return ()
            out = []
            if "worst" in x:
                out.append("a team off its worst defensive night of the season")
            if "best" in x:
                out.append("a team off its best defensive night of the season")
            return out
        run(f"s10_{lg}_the_night_the_defense_broke", lg, keep, d1, tot=tot)


if __name__ == "__main__":
    want = sys.argv[1:] or ["s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8", "s9", "s10"]
    for w in want:
        globals()[w]()
