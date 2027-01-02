"""1/2 daily studies - S1-S7: THE NFL PLAYOFFS, a first read (SPORTS_FINDINGS had the teasers and nothing else).
nflverse games.csv: every playoff game 1999-2025 (311; closing spread on all, closing moneylines 2006-25), each
team's regular season before it (no look-ahead: only games played before the playoff game). Cells fixed before the run.
Halves: A = 1999-2012, B = 2013-2025 (moneyline: A = 2006-15, B = 2016-25).

  s1  THE BASE BY ROUND: the home side, the favorite, the road favorite, the big favorite, the better record on the road
  s2  THE BYE: the rested seed in the divisional round
  s3  THE QUARTERBACK'S FIRST PLAYOFF START
  s4  THE REMATCH: the two met in the regular season
  s5  HOW THEY CAME IN: the streak, the last game, the last playoff game
  s6  THE RESTED QUARTERBACK: the regular starter sat the final week
  s7  THE TOTAL: by round, the cold, the wind, the roof, the number
python results/studies/daily_0102/s_nfl_playoffs.py"""
import csv
import math
import os
import random
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
NFLV = "/home/user/nflverse/nfldata/data"
OUT = []
CELLS = [0]


def p(s=""):
    OUT.append(s)
    print(s)


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def dec(o):
    return 1 + (o / 100 if o > 0 else 100 / -o)


def load():
    rows = []
    for r in csv.DictReader(open(os.path.join(NFLV, "games.csv"))):
        hs, as_ = num(r["home_score"]), num(r["away_score"])
        if hs is None or as_ is None:
            continue
        r["hs"], r["as"], r["s"] = hs, as_, int(r["season"])
        r["sp"] = num(r["spread_line"])
        r["mlh"], r["mla"] = num(r["home_moneyline"]), num(r["away_moneyline"])
        r["tl"] = num(r["total_line"])
        rows.append(r)
    rows.sort(key=lambda r: (r["gameday"], r["gametime"] or ""))
    return rows


class Cell:
    def __init__(self):
        self.a = []          # (season, ats +1 / -1 / 0)
        self.m = []          # (season, won, need, dec)

    def add(self, g, side):
        home = side == "home"
        if g["sp"] is not None:
            d = (g["hs"] - g["as"]) - g["sp"]
            d = d if home else -d
            self.a.append((g["s"], 1 if d > 0 else -1 if d < 0 else 0))
        if g["mlh"] and g["mla"] and g["hs"] != g["as"]:
            ph, pa = 1 / dec(g["mlh"]), 1 / dec(g["mla"])
            nv = ph / (ph + pa)
            won = (g["hs"] > g["as"]) == home
            self.m.append((g["s"], won, nv if home else 1 - nv, dec(g["mlh"] if home else g["mla"])))


def ats_line(rs):
    w = sum(1 for _, x in rs if x > 0)
    l_ = sum(1 for _, x in rs if x < 0)
    n = w + l_
    if not n:
        return "-"
    z = (w - n / 2) / math.sqrt(n / 4)
    return f"{w}-{l_} {100 * w / n:.1f}% z{z:+.1f}"


def show(name, c, mn=12):
    CELLS[0] += 1
    n = sum(1 for _, x in c.a if x)
    if n < mn:
        p(f"  {name:74s} n {n} - too few")
        return
    A = [x for x in c.a if x[0] <= 2012]
    B = [x for x in c.a if x[0] >= 2013]
    line = f"  {name:74s} ATS {ats_line(c.a):22s} | A {ats_line(A):20s} | B {ats_line(B):20s}"
    if c.m:
        w = sum(1 for _, won, _, _ in c.m if won)
        e = sum(nd for _, _, nd, _ in c.m)
        v = sum(nd * (1 - nd) for _, _, nd, _ in c.m)
        roi = sum((d - 1) if won else -1 for _, won, _, d in c.m) / len(c.m)
        ra = [((d - 1) if won else -1) for s, won, _, d in c.m if s <= 2015]
        rb = [((d - 1) if won else -1) for s, won, _, d in c.m if s >= 2016]
        line += (f" | ML {w} of {len(c.m)} vs {e:.1f} (z {(w - e) / math.sqrt(v):+.1f}) flat {100 * roi:+.1f}%"
                 f" [A {100 * sum(ra) / len(ra):+.0f}%/{len(ra)}" if ra else " [A -") + \
                (f" B {100 * sum(rb) / len(rb):+.0f}%/{len(rb)}]" if rb else " B -]")
    p(line)


def tot_show(name, gs, mn=12):
    CELLS[0] += 1
    o = sum(1 for g in gs if g["hs"] + g["as"] > g["tl"])
    u = sum(1 for g in gs if g["hs"] + g["as"] < g["tl"])
    n = o + u
    if n < mn:
        p(f"  {name:74s} n {n} - too few")
        return

    def h(lo, hi):
        x = [g for g in gs if lo <= g["s"] <= hi]
        oo = sum(1 for g in x if g["hs"] + g["as"] > g["tl"])
        uu = sum(1 for g in x if g["hs"] + g["as"] < g["tl"])
        return f"{oo}-{uu}"
    z = (o - n / 2) / math.sqrt(n / 4)
    miss = sum(g["hs"] + g["as"] - g["tl"] for g in gs) / len(gs)
    p(f"  {name:74s} over-under {o}-{u} ({100 * o / n:.1f}% over, z{z:+.1f}) | A {h(1999, 2012)} | B {h(2013, 2025)} | "
      f"the games ran {miss:+.1f} pts against the number")


def main():
    rows = load()
    reg = defaultdict(list)          # (season, team) -> regular-season games in order
    po = [r for r in rows if r["game_type"] != "REG"]
    for r in rows:
        if r["game_type"] == "REG":
            reg[(r["s"], r["home_team"])].append(r)
            reg[(r["s"], r["away_team"])].append(r)
    qb_starts = defaultdict(int)     # playoff starts before a game (from 1999)
    po_hist = defaultdict(list)      # (season, team) -> playoff games this postseason so far
    C = defaultdict(Cell)
    T = defaultdict(list)
    RN = {"WC": "wild card", "DIV": "divisional", "CON": "conference title", "SB": "Super Bowl"}

    def mar(g, t):
        return (g["hs"] - g["as"]) if g["home_team"] == t else (g["as"] - g["hs"])

    def wins(s, t):
        return sum(1 for g in reg[(s, t)] if mar(g, t) > 0)

    def main_qb(s, t):
        c = defaultdict(int)
        for g in reg[(s, t)]:
            c[g["home_qb_id"] if g["home_team"] == t else g["away_qb_id"]] += 1
        return max(c, key=c.get) if c else None

    for g in po:
        s, rd = g["s"], g["game_type"]
        neutral = g["location"] == "Neutral"
        fav = None if not g["sp"] else ("home" if g["sp"] > 0 else "away")
        info = {}
        for side, t, o in (("home", g["home_team"], g["away_team"]), ("away", g["away_team"], g["home_team"])):
            qb = g[f"{side}_qb_id"]
            rg = reg[(s, t)]
            streak = 0
            for x in reversed(rg):
                if mar(x, t) > 0:
                    streak += 1
                else:
                    break
            last = rg[-1] if rg else None
            last_qb = (last["home_qb_id"] if last["home_team"] == t else last["away_qb_id"]) if last else None
            meet = [x for x in rg if o in (x["home_team"], x["away_team"])]
            info[side] = {"t": t, "o": o, "qb": qb, "starts": qb_starts[qb], "rest": num(g[f"{side}_rest"]),
                          "w": wins(s, t), "streak": streak, "lost_last": bool(last and mar(last, t) < 0),
                          "l3": sum(1 for x in rg[-3:] if mar(x, t) < 0), "meet": meet,
                          "sat": bool(last and main_qb(s, t) == qb and last_qb != qb),
                          "prev": po_hist[(s, t)][-1] if po_hist[(s, t)] else None,
                          "pd": sum(mar(x, t) for x in rg)}
        for side in ("home", "away"):
            me, th = info[side], info["away" if side == "home" else "home"]
            isfav = fav == side
            tags = []
            # ---- S1 the base
            if rd != "SB":
                tags.append(f"S1 {side} side, every round before the Super Bowl")
                tags.append(f"S1 {RN[rd]}: the {side} side")
            if fav:
                tags.append("S1 the favorite, all playoff games" if isfav else "S1 the dog, all playoff games")
                tags.append(f"S1 {RN[rd]}: the {'favorite' if isfav else 'dog'}")
                if rd != "SB":
                    tags.append(f"S1 the {'road favorite' if (isfav and side == 'away') else 'home dog' if (not isfav and side == 'home') else 'home favorite' if isfav else 'road dog'}")
                a = abs(g["sp"])
                band = "under 3" if a < 3 else "3-6.5" if a < 7 else "7+"
                tags.append(f"S1 the {'favorite' if isfav else 'dog'}, a spread of {band}")
            if rd != "SB" and side == "away" and me["w"] > th["w"]:
                tags.append("S1 the road team with MORE regular-season wins")
                if rd == "WC":
                    tags.append("S1 wild card: the road team with more wins")
            if rd != "SB" and side == "away" and me["pd"] > th["pd"]:
                tags.append("S1 the road team with the better point differential")
            # ---- S2 the bye
            if rd == "DIV" and (me["rest"] or 0) >= 13 and (th["rest"] or 0) <= 9:
                tags.append("S2 divisional: off the bye against a team that played last week")
                tags.append(f"S2 the bye team, {'2020 on (one bye a conference)' if s >= 2020 else 'before 2020'}")
                if fav:
                    a = abs(g["sp"])
                    tags.append(f"S2 the bye team laying {'7+' if (isfav and a >= 7) else 'under 7' if isfav else 'NOTHING (a dog)'}")
                pv = th["prev"]
                if pv:
                    tags.append("S2 the bye team against a wild-card winner that won by 10+" if abs(pv["hs"] - pv["as"]) >= 10
                                else "S2 the bye team against a wild-card winner that won by 9 or fewer")
            if rd == "CON" and me["prev"] is not None and len(po_hist[(s, me["t"])]) == 1 and len(po_hist[(s, th["t"])]) == 2:
                tags.append("S2 conference title: the team that had the bye against one that did not")
            # ---- S3 the first playoff start
            if me["starts"] == 0 and th["starts"] >= 1 and s >= 2002:
                tags.append("S3 QB's FIRST playoff start against a QB who has started one")
                if th["starts"] >= 3:
                    tags.append("S3 first start against a QB with 3+ playoff starts")
                tags.append(f"S3 first start, {'at home' if side == 'home' else 'on the road'}" if not neutral else "S3 first start, neutral")
                if fav:
                    tags.append(f"S3 first start, as the {'favorite' if isfav else 'dog'}")
            if me["starts"] >= 5 and th["starts"] <= 1 and s >= 2002:
                tags.append("S3 the old hand (5+ starts) against a QB with 0-1")
            # ---- S4 the rematch
            if me["meet"]:
                lastm = me["meet"][-1]
                tags.append("S4 a rematch: every side")
                if mar(lastm, me["t"]) < 0:
                    tags.append("S4 LOST the last regular-season meeting")
                    if mar(lastm, me["t"]) <= -14:
                        tags.append("S4 lost the last meeting by 14+")
                    if fav:
                        tags.append(f"S4 lost the last meeting, now the {'favorite' if isfav else 'dog'}")
                if len(me["meet"]) >= 2 and all(mar(x, me["t"]) < 0 for x in me["meet"]):
                    tags.append("S4 swept 0-2 in the regular season (the third meeting)")
                if len(me["meet"]) >= 2 and sum(1 for x in me["meet"] if mar(x, me["t"]) > 0) == 1:
                    tags.append("S4 split the two regular-season meetings: every side")
                if lastm["week"] and int(lastm["week"]) >= 16 and mar(lastm, me["t"]) < 0:
                    tags.append("S4 lost to them in the last three weeks of the season")
            elif rd != "SB":
                tags.append("S4 no regular-season meeting: the home side" if side == "home" else "S4 no regular-season meeting: the road side")
            # ---- S5 how they came in
            first = me["prev"] is None
            if first:
                if me["streak"] >= 4 and th["streak"] < 4:
                    tags.append("S5 first playoff game: came in on 4+ straight wins (the other side did not)")
                if me["lost_last"] and not th["lost_last"]:
                    tags.append("S5 first playoff game: LOST the final regular-season game (the other side won)")
                if me["l3"] >= 2 and th["l3"] <= 1:
                    tags.append("S5 first playoff game: lost 2+ of the last 3 (the other side 0-1)")
                if me["streak"] >= 6:
                    tags.append("S5 first playoff game: came in on 6+ straight")
            else:
                pv = me["prev"]
                m = mar(pv, me["t"])
                if m >= 14:
                    tags.append("S5 won the last playoff game by 14+")
                if m <= 3:
                    tags.append("S5 won the last playoff game by 3 or fewer / in overtime")
                if pv["sp"] is not None:
                    was_dog = (pv["sp"] > 0) != (pv["home_team"] == me["t"])
                    if was_dog:
                        tags.append("S5 won the last playoff game as the DOG")
                        if fav and not isfav:
                            tags.append("S5 the upset winner, a dog again")
                if pv["home_team"] != me["t"] and side == "away" and pv["location"] != "Neutral":
                    tags.append("S5 a second straight road playoff game")
            # ---- S6 the rested quarterback
            if first and me["sat"]:
                tags.append("S6 the regular QB SAT the final week, his first playoff game since")
                if not th["sat"]:
                    tags.append("S6 the rested QB against a QB who played the final week")
                if (me["rest"] or 0) >= 13:
                    tags.append("S6 the rested QB off the bye too (3+ weeks since his last snap)")
                else:
                    tags.append("S6 the rested QB in the wild-card round")
            for t_ in tags:
                C[t_].add(g, side)
        # ---- S7 the total
        if g["tl"] is not None:
            T["S7 every playoff game"].append(g)
            T[f"S7 {RN[rd]}"].append(g)
            tmp, wind, roof = num(g["temp"]), num(g["wind"]), g["roof"]
            if roof in ("dome", "closed"):
                T["S7 indoors (a dome / the roof closed)"].append(g)
            else:
                T["S7 outdoors"].append(g)
                if tmp is not None and tmp <= 32:
                    T["S7 outdoors, 32 F or colder"].append(g)
                if tmp is not None and tmp <= 20:
                    T["S7 outdoors, 20 F or colder"].append(g)
                if wind is not None and wind >= 15:
                    T["S7 outdoors, wind 15+ mph"].append(g)
            T["S7 a total of 48+" if g["tl"] >= 48 else "S7 a total of 41 or less" if g["tl"] <= 41 else "S7 a total of 41.5-47.5"].append(g)
            if g["div_game"] == "1":
                T["S7 a division rematch"].append(g)
            if info["home"]["meet"]:
                T["S7 any regular-season rematch"].append(g)
            if g["sp"] is not None and abs(g["sp"]) >= 7:
                T["S7 a spread of 7+"].append(g)
            if info["home"]["starts"] == 0 or info["away"]["starts"] == 0:
                T["S7 a QB making his first playoff start"].append(g)
            if rd == "DIV":
                pv = info["away"]["prev"]
                if pv and pv["tl"] is not None and pv["hs"] + pv["as"] > pv["tl"]:
                    T["S7 divisional: the visitor's wild-card game went over"].append(g)
        for side in ("home", "away"):
            qb_starts[g[f"{side}_qb_id"]] += 1
            po_hist[(s, info[side]["t"])].append(g)

    p(f"NFL playoff games 1999-2025: {len(po)}; with a closing spread {sum(1 for g in po if g['sp'] is not None)}; "
      f"with closing moneylines {sum(1 for g in po if g['mlh'] and g['mla'])} (2006-25)")
    last = None
    for k in sorted(C, key=lambda k: (k[:3], -len(C[k].a))):
        if k[:2] != last:
            p(f"\n== {k[:2]}")
            last = k[:2]
        show(k[3:], C[k])
    p("\n== S7 the total")
    for k in sorted(T, key=lambda k: -len(T[k])):
        tot_show(k[3:], T[k])
    p(f"\ncells: {CELLS[0]}")
    with open(os.path.join(HERE, "s1_s7_nfl_playoffs_out.txt"), "w") as f:
        f.write("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main()
