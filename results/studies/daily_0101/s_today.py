"""1/1 daily studies - TEN NEW READS on the 12/5 rig (daily_1205/s_today.py: every finished game oldest first, ESPN's
close at its own juice, the open beside it, regular season, nothing from after the game) and nflverse's files.
Each checked against SPORTS_FINDINGS.md first (0 hits: a hockey / NBA record padded by one-goal / close / overtime
wins read against the price, the first period / first quarter, the puck line's price as a second opinion, the
moneyline against the spread, nflverse's win totals and weekly standings, the bowl layoff gap as a side).
Cells fixed before the run.

  s1  NHL        THE ONE-GOAL TEAM (the 🎬 card fact: half or more of their wins by one goal - is it priced?)
  s2  NHL        THE RECORD PADDED AFTER REGULATION (a third or more of the wins in overtime / a shootout)
  s3  NBA/CBB    THE CLOSE-GAME RECORD (games decided by 5 or fewer / in overtime: won 70%+ / 30% or less)
  s4  NHL/NBA    THE FAST STARTER (the first period / first quarter margin a game, the league's top / bottom fifth)
  s5  NHL        THE PUCK LINE'S PRICE AS A SECOND OPINION (the dog's +1.5 price against what its moneyline implies)
  s6  NBA/CBB/FB THE MONEYLINE AGAINST THE SPREAD (a dog paid more / less than its spread implies)
  s7  NFL        THE PRESEASON WIN TOTAL (nflverse win_totals 2003-20): weeks 10+, the team well over / under its pace
  s8  NFL        THE STANDINGS (nflverse weekly_standings): the last 4 weeks - a top-5 draft slot, the soft record
  s9  CFB        THE BOWL LAYOFF GAP (one team played a game a week or more after the other's last)
  s10 NHL        THE FAVORITE THE MONEY CAME TO BEFORE 8 AM (the paid history 2021-23: the first look -> the morning look)
python results/studies/daily_0101/s_today.py [s1 ... s10]"""
import csv
import gzip
import json
import math
import os
import random
import statistics
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "daily_1205"))
import lib  # noqa: E402
lib.OUT = HERE
import st  # noqa: E402
import s_today as T  # noqa: E402
import sports_data as sd  # noqa: E402

run, mar, hours = T.run, T.mar, T.hours
NFLV = "/home/user/nflverse/nfldata/data"


def home_out():
    src = os.path.join(os.path.dirname(HERE), "daily_1205")      # (the 12/5 writer saves beside itself - bring ours home)
    for fn in os.listdir(src):
        if fn.startswith("s0101_"):
            os.replace(os.path.join(src, fn), os.path.join(HERE, fn[6:]))


_LS = {}


def ls_of(lg):
    """{gid: ([home periods], [away periods])} off the game files' line scores"""
    if lg not in _LS:
        out = {}
        for g in sd.load_games(lg).values():
            try:
                a = [int(x) for x in (g.get("ls_home") or "").split(",") if x != ""]
                b = [int(x) for x in (g.get("ls_away") or "").split(",") if x != ""]
            except ValueError:
                continue
            if a and b:
                out[g["id"]] = (a, b)
        _LS[lg] = out
    return _LS[lg]


def s1():
    def make(g, side, me, th, r, hist):
        out = []
        for who, t in (("WE", me), ("ACROSS: THEY", th)):
            hs_ = hist.get((g["season"], t)) or []
            wins = [x for x in hs_ if mar(x, t) > 0]
            if len(wins) < 8:
                continue
            thin = [x for x in wins if mar(x, t) == 1]
            sh = len(thin) / len(wins)
            if sh >= 0.5:
                out.append(f"{who} a ONE-GOAL TEAM: half or more of 8+ wins by one goal")
                if sh >= 0.6:
                    out.append(f"{who} one-goal team, 60%+ of the wins")
                if len(hs_) >= 30:
                    out.append(f"{who} one-goal team, 30+ games in")
            elif sh <= 0.25:
                out.append(f"{who} wins going away: a quarter or fewer of 8+ wins by one goal")
        return out
    run("s0101_s1_nhl_the_one_goal_team", "nhl", make)


def s2():
    def make(g, side, me, th, r, hist):
        out = []
        for who, t in (("WE", me), ("ACROSS: THEY", th)):
            hs_ = hist.get((g["season"], t)) or []
            wins = [x for x in hs_ if mar(x, t) > 0]
            if len(wins) < 8:
                continue
            extra = [x for x in wins if x["periods"] > 3]
            so = [x for x in wins if x["periods"] >= 5]
            if len(extra) / len(wins) >= 1 / 3:
                out.append(f"{who} PADDED AFTER REGULATION: a third or more of 8+ wins in overtime / a shootout")
            if len(extra) / len(wins) <= 0.1:
                out.append(f"{who} regulation winners: a tenth or fewer of 8+ wins past regulation")
            if len(so) >= 4:
                out.append(f"{who} four or more shootout wins this season")
            lost_x = [x for x in hs_ if mar(x, t) < 0 and x["periods"] > 3]
            if len(lost_x) >= 6 and len(lost_x) >= 2 * len(extra):
                out.append(f"{who} the other way: 6+ losses past regulation, twice the wins there")
        return out
    run("s0101_s2_nhl_the_record_padded_after_regulation", "nhl", make)


def s3():
    for lg, by, d1set in (("nba", 5, None), ("ncaab", 5, "d1")):
        d1 = st.d1() if d1set else None

        def make(g, side, me, th, r, hist, by=by, lg=lg):
            out = []
            jan = g["start"][5:7] in ("01", "02", "03")
            for who, t in (("WE", me), ("ACROSS: THEY", th)):
                hs_ = hist.get((g["season"], t)) or []
                cl = [x for x in hs_ if abs(mar(x, t)) <= by or x["periods"] > (4 if lg == "nba" else 2)]
                if len(cl) < 6:
                    continue
                w = sum(1 for x in cl if mar(x, t) > 0) / len(cl)
                if w >= 0.7:
                    out.append(f"{who} WON THE CLOSE ONES: 70%+ of 6+ games decided by {by} or fewer / in overtime")
                    if jan:
                        out.append(f"{who} won the close ones, January-March")
                elif w <= 0.3:
                    out.append(f"{who} LOST THE CLOSE ONES: 30% or fewer of 6+")
                    if jan:
                        out.append(f"{who} lost the close ones, January-March")
            return out
        run(f"s0101_s3_{lg}_the_close_game_record", lg, make, d1)


def s4():
    for lg, mn in (("nhl", 15), ("nba", 15)):
        LS = ls_of(lg)
        state = defaultdict(lambda: [0, 0.0])                # (season, team) -> [games, first-period margin]

        def every(g, LS=LS, state=state):
            x = LS.get(g["id"])
            if not x:
                return
            d = x[0][0] - x[1][0]
            for t, s in ((g["home"], d), (g["away"], -d)):
                v = state[(g["season"], t)]
                v[0] += 1
                v[1] += s

        def make(g, side, me, th, r, hist, state=state, mn=mn, lg=lg):
            out = []
            rk = sorted((v[1] / v[0], t) for (s, t), v in state.items() if s == g["season"] and v[0] >= mn)
            if len(rk) < 20:
                return out
            pos = {t: i for i, (_, t) in enumerate(rk)}
            n = len(rk)
            word = "first period" if lg == "nhl" else "first quarter"
            for who, t in (("WE", me), ("ACROSS: THEY", th)):
                if t not in pos:
                    continue
                if pos[t] >= n - n // 5:
                    out.append(f"{who} a FAST STARTER: the league's top fifth by {word} margin")
                elif pos[t] < n // 5:
                    out.append(f"{who} a SLOW STARTER: the league's bottom fifth by {word} margin")
            if me in pos and th in pos:
                if pos[me] >= n - n // 5 and pos[th] < n // 5:
                    out.append("WE the fast starter AGAINST a slow starter")
                if pos[th] >= n - n // 5 and pos[me] < n // 5:
                    out.append("WE the slow starter AGAINST a fast starter")
            return out
        run(f"s0101_s4_{lg}_the_fast_starter", lg, make, None, every=every)



# ------------------------------------------------------------------ the plain cell printer (s5 - s10)
class Out:
    def __init__(self, tag):
        self.tag, self.lines = tag, []

    def p(self, t=""):
        self.lines.append(t)
        print(t)

    def save(self):
        with open(os.path.join(HERE, self.tag + "_out.txt"), "w") as f:
            f.write("\n".join(self.lines) + "\n")


def cell(O, name, rs, split, pool=None):
    """rs: [(season, won 0/1, decimal price, no-vig p)] - wins against the no-vig price, flat 1u, halves, seasons, a
    price-matched placebo of 2,000 against pool"""
    if len(rs) < 20:
        O.p(f"  {name:84s} n {len(rs)} - too few")
        return

    def h(v):
        if not v:
            return "-"
        w = sum(x[1] for x in v)
        e = sum(x[3] for x in v)
        var = sum(x[3] * (1 - x[3]) for x in v) or 1
        roi = sum((x[2] - 1) if x[1] else -1 for x in v) / len(v) * 100
        return f"{w} of {len(v)} vs {e:.1f} (z{(w - e) / math.sqrt(var):+.1f}) {roi:+.1f}%"
    pl = ""
    if pool:
        rnd = random.Random(7)
        bk = defaultdict(list)
        for x in pool:
            bk[int(x[3] * 100 / 3)].append(x)
        tgt = sum(x[1] - x[3] for x in rs)
        c = 0
        for _ in range(2000):
            t = 0.0
            for x in rs:
                q = rnd.choice(bk.get(int(x[3] * 100 / 3)) or pool)
                t += q[1] - q[3]
            c += (t >= tgt) if tgt >= 0 else (t <= tgt)
        pl = f" | placebo {c}/2000"
    by = defaultdict(float)
    for x in rs:
        by[x[0]] += (x[2] - 1) if x[1] else -1
    O.p(f"  {name:84s} {h(rs)} | A {h([x for x in rs if x[0] < split])} | B {h([x for x in rs if x[0] >= split])} | seas up {sum(v > 0 for v in by.values())}/{len(by)}{pl}")


def acell(O, name, rs, split):
    """rs: [(season, covered 1/0)] at -110"""
    rs = [x for x in rs if x[1] is not None]
    if len(rs) < 20:
        O.p(f"  {name:84s} n {len(rs)} - too few")
        return

    def h(v):
        if not v:
            return "-"
        w, n = sum(c for _, c in v), len(v)
        return f"{w}-{n - w} {w / n * 100:.1f}% ({(w * 0.9091 - (n - w)) / n * 100:+.1f}%, z{(w - n / 2) / math.sqrt(n / 4):+.1f})"
    by = defaultdict(list)
    for s_, c in rs:
        by[s_].append(c)
    up = sum(1 for v in by.values() if sum(v) * 2 > len(v))
    O.p(f"  {name:84s} {h(rs)} | A {h([x for x in rs if x[0] < split])} | B {h([x for x in rs if x[0] >= split])} | seas over half {up}/{len(by)}")


def side_rows(lg, d1=None):
    """every priced regular-season side at the close: dicts with season, won, o, dec, p (no-vig), sp (the side's
    spread), cov (1/0/None), spo (the side's spread price), spo_opp"""
    out = []
    for g in st.priced(lg, d1):
        ph = lib.nv(g["mlh"], g["mla"])
        m = g["hs"] - g["as"]
        for side in ("home", "away"):
            hm = side == "home"
            o = g["mlh"] if hm else g["mla"]
            sp = None if g["sp"] is None else (g["sp"] if hm else -g["sp"])
            r_ = None if sp is None else ((m if hm else -m) + sp)
            out.append({"g": g, "side": side, "sea": g["season"], "won": int((m > 0) == hm), "o": o, "dec": lib.dec(o),
                        "p": ph if hm else 1 - ph, "sp": sp, "cov": None if not r_ else int(r_ > 0),
                        "spo": g["spho"] if hm else g["spao"], "spo_opp": g["spao"] if hm else g["spho"]})
    return out


def q(r):
    return (r["sea"], r["won"], r["dec"], r["p"])


def s5():
    O = Out("s5_nhl_the_puck_line_price")
    R = [r for r in side_rows("nhl") if r["sp"] is not None and abs(r["sp"]) == 1.5 and r["spo"] and r["spo_opp"]]
    for r in R:
        r["qc"] = lib.nv(r["spo"], r["spo_opp"])            # the no-vig chance this side covers its puck line
    dogs = [r for r in R if 100 <= r["o"] <= 350 and r["sp"] == 1.5]
    favs = [r for r in R if -150 <= r["o"] <= -101 and r["sp"] == -1.5]
    O.p("== S5. HOCKEY, THE PUCK LINE'S PRICE AS A SECOND OPINION (ESPN's close, 2018-26; A = 2018-22, B = 2023-26).")
    O.p("   For each side: the no-vig chance its puck line covers, against the median for sides at the same moneyline")
    O.p("   (2-point buckets of the no-vig win chance). A dog whose +1.5 is priced SHORTER than its moneyline implies = the")
    O.p("   book sees a closer game than the moneyline says; LONGER = the book sees the blowout.")
    for nm, S in (("dog +100..+350", dogs), ("small fav -150..-101", favs)):
        bk = defaultdict(list)
        for r in S:
            bk[int(r["p"] * 50)].append(r["qc"])
        med = {k: statistics.median(v) for k, v in bk.items() if len(v) >= 30}
        S2 = [r for r in S if int(r["p"] * 50) in med]
        for r in S2:
            r["res"] = r["qc"] - med[int(r["p"] * 50)]
        xs = sorted(r["res"] for r in S2)
        lo, hi = xs[len(xs) // 5], xs[-len(xs) // 5]
        pool = [q(r) for r in S2]
        O.p(f"\n-- {nm} (the fifths cut at {lo * 100:+.1f} / {hi * 100:+.1f} points of cover chance)")
        cell(O, f"{nm}: every side", pool, 2023)
        cell(O, f"{nm}: the puck line says MORE than the moneyline (top fifth)", [q(r) for r in S2 if r["res"] >= hi], 2023, pool)
        cell(O, f"{nm}: the puck line says LESS than the moneyline (bottom fifth)", [q(r) for r in S2 if r["res"] <= lo], 2023, pool)
        cell(O, f"{nm}: the top tenth", [q(r) for r in S2 if r["res"] >= xs[-len(xs) // 10]], 2023, pool)
        cell(O, f"{nm}: the bottom tenth", [q(r) for r in S2 if r["res"] <= xs[len(xs) // 10]], 2023, pool)
    O.save()


def s6():
    O = Out("s6_the_moneyline_against_the_spread")
    O.p("== S6. THE MONEYLINE AGAINST THE SPREAD (ESPN's close; the side's no-vig moneyline chance against the median for")
    O.p("   sides at the same spread number; a dog paid MORE than its spread implies = the bottom fifth of that gap).")
    for lg, d1set, split in (("nba", None, 2023), ("ncaab", "d1", 2023), ("ncaaf", None, 2022), ("nfl", None, 2022)):
        d1 = st.d1() if d1set else None
        R = [r for r in side_rows(lg, d1) if r["sp"] is not None]
        bk = defaultdict(list)
        for r in R:
            bk[r["sp"]].append(r["p"])
        med = {k: statistics.median(v) for k, v in bk.items() if len(v) >= 40}
        for nm, lo_o, hi_o in (("dog +100..+350", 100, 350), ("small fav -150..-101", -150, -101)):
            S = [r for r in R if lo_o <= r["o"] <= hi_o and r["sp"] in med]
            if len(S) < 200:
                continue
            for r in S:
                r["res"] = r["p"] - med[r["sp"]]
            xs = sorted(r["res"] for r in S)
            lo, hi = xs[len(xs) // 5], xs[-len(xs) // 5]
            pool = [q(r) for r in S]
            O.p(f"\n-- {lg} {nm} (the fifths cut at {lo * 100:+.1f} / {hi * 100:+.1f} points of win chance)")
            cell(O, f"{lg} {nm}: every side", pool, split)
            cell(O, f"{lg} {nm}: the moneyline says MORE chance than the spread (top fifth - paid less)", [q(r) for r in S if r["res"] >= hi], split, pool)
            cell(O, f"{lg} {nm}: the moneyline says LESS chance than the spread (bottom fifth - paid more)", [q(r) for r in S if r["res"] <= lo], split, pool)
            acell(O, f"{lg} {nm}: top fifth, against the spread", [(r["sea"], r["cov"]) for r in S if r["res"] >= hi], split)
            acell(O, f"{lg} {nm}: bottom fifth, against the spread", [(r["sea"], r["cov"]) for r in S if r["res"] <= lo], split)
    O.save()


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def nfl_games():
    R = [r for r in csv.DictReader(open(os.path.join(NFLV, "games.csv"))) if r["game_type"] == "REG" and r["home_score"] not in ("", "NA")]
    for r in R:
        r["s"], r["w"] = int(r["season"]), int(r["week"])
        r["m"] = float(r["home_score"]) - float(r["away_score"])
        r["sp"] = num(r["spread_line"])                      # + = the home team lays points
        r["hml"], r["aml"] = num(r["home_moneyline"]), num(r["away_moneyline"])
    return R


def nfl_sides(r):
    """[(team, is_home, covered 1/0/None, (season, won, dec, p) or None)]"""
    out = []
    ph = lib.nv(r["hml"], r["aml"]) if r["hml"] and r["aml"] else None
    for hm in (True, False):
        t = r["home_team"] if hm else r["away_team"]
        cov = None
        if r["sp"] is not None:
            x = (r["m"] - r["sp"]) * (1 if hm else -1)
            cov = None if x == 0 else int(x > 0)
        ml = None
        if ph is not None and r["m"] != 0:
            o = r["hml"] if hm else r["aml"]
            ml = (r["s"], int((r["m"] > 0) == hm), lib.dec(o), ph if hm else 1 - ph, o)
        out.append((t, hm, cov, ml))
    return out


def s7():
    O = Out("s7_nfl_the_preseason_win_total")
    WT = {(int(r["season"]), r["team"]): float(r["line"]) for r in csv.DictReader(open(os.path.join(NFLV, "win_totals.csv")))}
    R = nfl_games()
    rec = defaultdict(lambda: [0.0, 0])
    A = defaultdict(list)
    M = defaultdict(list)
    for r in sorted(R, key=lambda r: (r["s"], r["w"])):
        if 2003 <= r["s"] <= 2020 and r["w"] >= 10:
            st_ = {}
            for t in (r["home_team"], r["away_team"]):
                w, n = rec[(r["s"], t)]
                line = WT.get((r["s"], t))
                st_[t] = None if line is None or n < 8 else w / n * 16 - line
            for t, hm, cov, ml in nfl_sides(r):
                th = r["away_team"] if hm else r["home_team"]
                d, dt = st_.get(t), st_.get(th)
                names = ["BASE every side, weeks 10+"]
                if d is not None:
                    if d >= 3:
                        names.append("WE well OVER the win total's pace (3+ wins)")
                    if d <= -3:
                        names.append("WE well UNDER the win total's pace (3+ wins)")
                    if d <= -3 and r["w"] >= 15:
                        names.append("WE well under, weeks 15+")
                    if d >= 3 and r["w"] >= 15:
                        names.append("WE well over, weeks 15+")
                if d is not None and dt is not None:
                    if d <= -3 and dt >= 3:
                        names.append("WE well under AGAINST a team well over")
                    if d >= 3 and dt <= -3:
                        names.append("WE well over AGAINST a team well under")
                for nm in names:
                    A[nm].append((r["s"], cov))
                    if ml:
                        band = "dog +100..+350" if 100 <= ml[4] <= 350 else "small fav -150..-101" if -150 <= ml[4] <= -101 else "fav past -150" if ml[4] < -150 else None
                        if band:
                            M[(nm, band)].append(ml[:4])
        for t, won in ((r["home_team"], r["m"] > 0), (r["away_team"], r["m"] < 0)):
            v = rec[(r["s"], t)]
            v[0] += 1.0 if won else 0.5 if r["m"] == 0 else 0.0
            v[1] += 1
    O.p("== S7. THE NFL, THE PRESEASON WIN TOTAL (nflverse win_totals.csv 2003-20 - never read; weeks 10+, a team 8+ games in;")
    O.p("   pace = wins a game x 16 against the preseason line; nflverse's closes (moneylines from 2006); A = 2003-11, B = 2012-20)")
    O.p("\n-- against the spread")
    for nm in A:
        acell(O, nm, A[nm], 2012)
    for band in ("dog +100..+350", "small fav -150..-101", "fav past -150"):
        O.p(f"\n-- {band}")
        pool = M[("BASE every side, weeks 10+", band)]
        for nm in A:
            cell(O, nm, M[(nm, band)], 2012, pool if nm[:4] != "BASE" else None)
    O.save()


def s8():
    O = Out("s8_nfl_the_standings")
    ST = {}
    for r in csv.DictReader(open(os.path.join(NFLV, "weekly_standings.csv"))):
        ST[(int(r["season"]), int(r["week"]), r["team"])] = r
    R = nfl_games()
    last = defaultdict(int)
    for r in R:
        last[r["s"]] = max(last[r["s"]], r["w"])
    A, M = defaultdict(list), defaultdict(list)
    for r in R:
        if r["s"] < 2002 or r["s"] > 2025 or r["w"] < 10:
            continue
        late = r["w"] >= last[r["s"]] - 3
        x = {}
        for t in (r["home_team"], r["away_team"]):
            x[t] = ST.get((r["s"], r["w"] - 1, t)) or ST.get((r["s"], r["w"] - 2, t))   # (a bye: the week before)
        for t, hm, cov, ml in nfl_sides(r):
            th = r["away_team"] if hm else r["home_team"]
            a, b = x.get(t), x.get(th)
            names = ["BASE every side, weeks 10+"]
            if a:
                do, sov, wp = num(a["draft_order"]), num(a["sov"]), num(a["win_pct"])
                if late and do is not None and do <= 5:
                    names.append("WE hold a top-5 draft slot, the last 4 weeks")
                    if b and num(b["seed"]) is not None:
                        names.append("WE a top-5 draft slot AGAINST a team in a playoff seat, the last 4 weeks")
                if wp is not None and wp >= 0.6 and sov is not None and sov <= 0.4:
                    names.append("WE a SOFT RECORD: .600+ with the teams we beat at .400 or worse")
                if wp is not None and wp >= 0.6 and sov is not None and sov >= 0.5:
                    names.append("WE a hard-earned record: .600+ with the teams we beat at .500+")
                if wp is not None and wp <= 0.4 and num(a["sos"]) is not None and num(a["sos"]) >= 0.55:
                    names.append("WE .400 or worse against a .550+ schedule")
            if b:
                wpb, sovb = num(b["win_pct"]), num(b["sov"])
                if wpb is not None and wpb >= 0.6 and sovb is not None and sovb <= 0.4:
                    names.append("ACROSS: THEY a soft record")
                dob = num(b["draft_order"])
                if late and dob is not None and dob <= 5:
                    names.append("ACROSS: THEY hold a top-5 draft slot, the last 4 weeks")
            for nm in names:
                A[nm].append((r["s"], cov))
                if ml:
                    band = "dog +100..+350" if 100 <= ml[4] <= 350 else "small fav -150..-101" if -150 <= ml[4] <= -101 else "fav past -150" if ml[4] < -150 else None
                    if band:
                        M[(nm, band)].append(ml[:4])
    O.p("== S8. THE NFL, THE STANDINGS GOING IN (nflverse weekly_standings.csv 2002-25 - never read: the draft slot, the")
    O.p("   strength of victory / schedule as they stood the week before; weeks 10+; A = 2002-13, B = 2014-25)")
    O.p("\n-- against the spread")
    for nm in A:
        acell(O, nm, A[nm], 2014)
    for band in ("dog +100..+350", "small fav -150..-101", "fav past -150"):
        O.p(f"\n-- {band}")
        pool = M[("BASE every side, weeks 10+", band)]
        for nm in A:
            cell(O, nm, M[(nm, band)], 2014, pool if nm[:4] != "BASE" else None)
    O.save()


def s9():
    O = Out("s9_ncaaf_the_bowl_layoff_gap")
    allf = lib.all_finals("ncaaf")
    lastg = {}
    prev = {}
    for g in allf:
        for t in (g["home"], g["away"]):
            if t in lastg and lastg[t]["season"] == g["season"]:
                prev[(g["id"], t)] = lastg[t]
            lastg[t] = g
    A, M = defaultdict(list), defaultdict(list)
    n = 0
    for g in lib.finals("ncaaf"):
        md = g["start"][5:10]
        if not (g["stype"] == "3" or (md >= "12-14" or md <= "01-25")):
            continue
        if not (md >= "12-14" or md <= "01-25"):
            continue
        ph = lib.nv(g["mlh"], g["mla"])
        m = g["hs"] - g["as"]
        pa, pb = prev.get((g["id"], g["home"])), prev.get((g["id"], g["away"]))
        if not pa or not pb:
            continue
        n += 1
        da, db = lib.days_between(pa["start"], g["start"]), lib.days_between(pb["start"], g["start"])
        for hm in (True, False):
            t = g["home"] if hm else g["away"]
            mine, theirs = (da, db) if hm else (db, da)
            pm_ = pa if hm else pb
            o = g["mlh"] if hm else g["mla"]
            cov = None
            if g["sp"] is not None:
                x = (m + g["sp"]) * (1 if hm else -1)
                cov = None if x == 0 else int(x > 0)
            names = ["BASE every bowl side"]
            if theirs - mine >= 6:
                names.append("WE played a week or more after their last game (the title game / Army-Navy side)")
                names.append("WE played later, and " + ("WON" if T.mar(pm_, t) > 0 else "LOST") + " that game")
            if mine - theirs >= 6:
                names.append("WE have been off a week or more longer")
            if mine >= 28 and theirs >= 28:
                names.append("both off 4+ weeks")
            if T.mar(pm_, t) < 0:
                names.append("WE lost our last game")
            for nm in names:
                A[nm].append((g["season"], cov))
                band = "dog +100..+350" if 100 <= o <= 350 else "fav -350..-101" if -350 <= o <= -101 else None
                if band:
                    M[(nm, band)].append((g["season"], int((m > 0) == hm), lib.dec(o), ph if hm else 1 - ph))
    O.p(f"== S9. COLLEGE FOOTBALL, THE BOWL LAYOFF GAP ({n} priced bowl / playoff games Dec 14 - Jan 25, 2018-26; each team's")
    O.p("   days since its last game; A = 2018-21, B = 2022-26). The bowl DOG cuts (11/29, 12/16) and the total by the layoff")
    O.p("   (11/29 S9) are answered; the GAP between the two layoffs as a side is not.")
    O.p("\n-- against the spread")
    for nm in A:
        acell(O, nm, A[nm], 2022)
    for band in ("dog +100..+350", "fav -350..-101"):
        O.p(f"\n-- {band}")
        pool = M[("BASE every bowl side", band)]
        for nm in A:
            cell(O, nm, M[(nm, band)], 2022, pool if nm[:4] != "BASE" else None)
    O.save()


def s10():
    O = Out("s10_nhl_the_favorite_the_money_came_to")
    games = sd.load_games("nhl")
    by_day = {}
    for g in games.values():
        if g.get("status") == "final":
            by_day.setdefault(g["start"][:10], []).append(g)
    looks = defaultdict(list)
    with gzip.open(os.path.join(sd.DATA, "odds_history", "icehockey_nhl.jsonl.gz"), "rt") as f:
        for ln in f:
            r = json.loads(ln)
            if "snap" in r and "b" in r:
                looks[r["id"]].append(r)
    rows = []
    for ev, ls in looks.items():
        ls.sort(key=lambda r: r["snap"])
        day = [r for r in ls if r["snap"][:10] == r["t"][:10] and r["snap"] < r["t"]]
        early = [r for r in ls if r["snap"][:10] < r["t"][:10]]
        if not day or not early:
            continue
        mo, fi = day[0], early[-1]                          # the game-day morning look, the look the morning before
        g, flip = lib._find(mo, by_day)
        if not g or flip:
            continue

        def med(r):
            hs = [lib.dec(v[0]) for v in r["b"].values() if v and v[0] is not None]
            as_ = [lib.dec(v[1]) for v in r["b"].values() if v and v[1] is not None]
            if len(hs) < 3 or len(as_) < 3:
                return None
            return statistics.median(hs), statistics.median(as_)
        a, b = med(mo), med(fi)
        if not a or not b:
            continue
        try:
            hs_, as_ = float(g["home_score"]), float(g["away_score"])
        except (TypeError, ValueError):
            continue
        if hs_ == as_:
            continue
        pm_ = (1 / a[0]) / (1 / a[0] + 1 / a[1])
        pf = (1 / b[0]) / (1 / b[0] + 1 / b[1])
        ch, ca = lib.num(g.get("ml_home")), lib.num(g.get("ml_away"))
        pc = lib.nv(ch, ca) if ch and ca else None
        for hm in (True, False):
            p_m, p_f = (pm_, pf) if hm else (1 - pm_, 1 - pf)
            d = a[0] if hm else a[1]
            mv = math.log(p_m / (1 - p_m)) - math.log(p_f / (1 - p_f))
            rows.append({"sea": lib.season(g["start"]), "won": int((hs_ > as_) == hm), "dec": d, "p": p_m, "o": lib.american(d),
                         "mv": mv, "pc": None if pc is None else (pc if hm else 1 - pc)})
    O.p(f"== S10. HOCKEY, THE FAVORITE THE MONEY CAME TO BEFORE THE BOARD (the paid history 2021-23, {len(rows) // 2} games with a")
    O.p("   look the morning before and a look on game morning (15:00Z); the move between them in logit - the board's own")
    O.p("   'sharp money' reason is 0.08+; graded AT THE MORNING PRICE (the median book); A = 2020-21 + 2021-22, B = 2022-23).")
    O.p("   Today's Panthers -142: opened -116, the only named reason 'sharp money'. The DOG side of this is answered (12/15).")
    for nm, lo, hi in (("small fav -150..-101 at the morning price", -150, -101), ("fav -200..-151", -200, -151)):
        S = [r for r in rows if lo <= r["o"] <= hi]
        pool = [q(r) for r in S]
        O.p(f"\n-- {nm}")
        cell(O, "every one", pool, 2022)
        cell(O, "the money came to it: 0.08+ since the morning before", [q(r) for r in S if r["mv"] >= 0.08], 2022, pool)
        cell(O, "the money came to it: 0.15+", [q(r) for r in S if r["mv"] >= 0.15], 2022, pool)
        cell(O, "no move (inside 0.04 either way)", [q(r) for r in S if abs(r["mv"]) < 0.04], 2022, pool)
        cell(O, "the money LEFT it: -0.08 or more", [q(r) for r in S if r["mv"] <= -0.08], 2022, pool)
        for lab, f_ in (("came to it 0.08+", lambda r: r["mv"] >= 0.08), ("no move", lambda r: abs(r["mv"]) < 0.04), ("left it", lambda r: r["mv"] <= -0.08)):
            v = [r["pc"] - r["p"] for r in S if f_(r) and r["pc"] is not None]
            if v:
                O.p(f"     the close against the morning price, {lab}: {statistics.mean(v) * 100:+.2f} points of win chance on {len(v)} (+ = it kept going)")
    O.save()


if __name__ == "__main__":
    for k in (sys.argv[1:] or ["s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8", "s9", "s10"]):
        globals()[k]()
    home_out()
