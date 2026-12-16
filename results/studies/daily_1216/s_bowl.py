"""12/16 daily studies - S1 / S2 / S3: THE BOWL OPT-OUT (the owner's question, asked by today's South Alabama +154 1u
Dog in the bowl in San Juan): players who sit a bowl for the draft / the transfer portal are on no injury report, so
the engine can't see them. What does that cost, and where is it in the price?

WHO SAT is read after the fact off the box scores (data/sports/roster/ncaaf_<season>.csv.gz, seasons 2021-25): a
team's REGULARS are fixed from its last 3 games before the bowl - the QB (most pass attempts), the top 2 ball carriers
(rush yards, the QB left out), the top 3 catchers (receiving yards), the top 5 tacklers. A regular with no line in the
bowl's box SAT. The same read on every regular-season game (game N against the 3 before it) is the base rate - a
catcher with no catch is "missing" there too, so everything is read against that base.
WEIGHT of a team's missing men: the QB 4, the lead back 2, a top-2 catcher 2, the rest 1 (sports_card_check.man_weight).

  s1  how often a regular sits a bowl against an ordinary week, by spot; by the team's side of the price
  s2  AT THE CLOSE (the game file's moneyline / spread): the side missing MORE (weight gap 3+) - wins against the
      no-vig close, ATS; the dog; the QB alone. Is the opt-out in the closing price?
  s3  THE MOVE (the paid history: the first fair look inside 8 days, the last look the day before, the close): how far
      the price moves to the side missing less; the dog at the EARLY price by who sat; bowls against ordinary weeks
      (the size of the move); every bowl dog +100..+350 at the first look / the day before / the close.
python results/studies/daily_1216/s_bowl.py"""
import csv
import gzip
import json
import math
import os
import random
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("STUDY_CACHE", os.path.join(os.path.expanduser("~"), ".cache", "d503_daily1216"))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "daily_1202"))
import lib  # noqa: E402
import sports_data as sd  # noqa: E402

L = []


def P(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    L.append(s)


def boxes():
    """{team: [(start, gid, {player: {group: yards / count}})]} sorted, and {gid: {team: set(players)}}"""
    by, played = defaultdict(dict), defaultdict(lambda: defaultdict(set))
    for y in range(2021, 2027):
        f = os.path.join(sd.DATA, "roster", f"ncaaf_{y}.csv.gz")
        if not os.path.exists(f):
            continue
        for r in csv.DictReader(gzip.open(f, "rt")):
            try:
                st = json.loads(r["stats"] or "{}")
            except ValueError:
                continue
            k = (r["team"], r["start"], r["gid"])
            d = by[k].setdefault(r["player"], {})
            grp = r["group"]
            if grp == "passing":
                try:
                    d["att"] = int(str(st.get("completions/passingAttempts", "0/0")).split("/")[1])
                except (ValueError, IndexError):
                    pass
            elif grp == "rushing":
                d["rush"] = lib.num(st.get("rushingYards")) or 0
            elif grp == "receiving":
                d["rec"] = lib.num(st.get("receivingYards")) or 0
            elif grp == "defensive":
                d["tck"] = lib.num(st.get("totalTackles")) or 0
            played[r["gid"]][r["team"]].add(r["player"])
    out = defaultdict(list)
    for (t, s, gid), d in by.items():
        out[t].append((s, gid, d))
    for t in out:
        out[t].sort()
    return out, played


def regulars(rows):
    """rows: the team's last 3 boxes -> [(player, spot, weight)]"""
    tot = defaultdict(lambda: defaultdict(float))
    for _, _, d in rows:
        for p, v in d.items():
            for k, x in v.items():
                tot[p][k] += x
    qb = max(tot, key=lambda p: tot[p].get("att", 0), default=None)
    out = []
    if qb and tot[qb].get("att", 0) >= 30:
        out.append((qb, "QB", 4))
    else:
        qb = None
    rb = [p for p in sorted(tot, key=lambda p: -tot[p].get("rush", 0)) if p != qb and tot[p].get("rush", 0) > 0][:2]
    for i, p in enumerate(rb):
        out.append((p, "RB1" if i == 0 else "RB2", 2 if i == 0 else 1))
    wr = [p for p in sorted(tot, key=lambda p: -tot[p].get("rec", 0)) if tot[p].get("rec", 0) > 0 and p not in rb][:3]
    for i, p in enumerate(wr):
        out.append((p, "WR12" if i < 2 else "WR3", 2 if i < 2 else 1))
    df = [p for p in sorted(tot, key=lambda p: -tot[p].get("tck", 0)) if tot[p].get("tck", 0) > 0][:5]
    for p in df:
        out.append((p, "DEF", 1))
    return out


def read_all():
    """{(gid, team): {"w": weight missing, "n": men missing, "qb": bool, "spots": [...], "reg": n}} for every game with
    3 boxes before it"""
    bx, played = boxes()
    out = {}
    for t, rows in bx.items():
        for i, (s, gid, _) in enumerate(rows):
            if i < 3 or lib.season(rows[i - 3][0]) != lib.season(s):
                continue
            reg = regulars(rows[i - 3:i])
            if len(reg) < 8:
                continue
            here = played[gid][t]
            miss = [(p, sp, w) for p, sp, w in reg if p not in here]
            out[(gid, t)] = {"w": sum(w for _, _, w in miss), "n": len(miss), "qb": any(sp == "QB" for _, sp, _ in miss),
                             "spots": [sp for _, sp, _ in miss], "reg": [sp for _, sp, _ in reg],
                             "off": sum(w for _, sp, w in miss if sp != "DEF")}
    return out


def z_wins(rows):
    """rows: [(won, p)] -> (wins, n, expected, z)"""
    n = len(rows)
    w = sum(1 for a, _ in rows if a)
    e = sum(p for _, p in rows)
    v = sum(p * (1 - p) for _, p in rows)
    return w, n, e, ((w - e) / math.sqrt(v) if v > 0 else 0.0)


def line(name, rows, prof=None):
    if not rows:
        P(f"  {name:66s} -")
        return
    w, n, e, z = z_wins(rows)
    s = f"  {name:66s} {w:4d} of {n:4d} against {e:6.1f} (z {z:+.1f})"
    if prof:
        s += f"  ROI {sum(prof) / len(prof) * 100:+6.1f}% on {len(prof)}"
    P(s)


def main():
    miss = read_all()
    fin = lib.finals("ncaaf")
    G = {g["id"]: g for g in fin}
    # ---- s1: the rate
    P("== S1. HOW OFTEN A REGULAR SITS: a bowl against an ordinary week (box scores 2021-25)")
    rate = defaultdict(lambda: [0, 0])
    tw = defaultdict(list)
    for (gid, t), m in miss.items():
        g = G.get(gid)
        if not g or g["season"] > 2025:
            continue
        kind = "BOWL" if g["stype"] == "3" else ("REG" if g["stype"] == "2" else None)
        if not kind:
            continue
        for sp in m["reg"]:
            rate[(kind, sp)][1] += 1
        for sp in m["spots"]:
            rate[(kind, sp)][0] += 1
        tw[kind].append(m["w"])
        tw[kind + " off"].append(m["off"])
    for sp in ("QB", "RB1", "RB2", "WR12", "WR3", "DEF"):
        a, b = rate[("REG", sp)], rate[("BOWL", sp)]
        P(f"  {sp:5s} ordinary week {a[0]:5d} of {a[1]:6d} = {a[0] / max(1, a[1]) * 100:4.1f}%   bowl {b[0]:4d} of {b[1]:4d} = {b[0] / max(1, b[1]) * 100:4.1f}%")
    for k in ("REG", "BOWL"):
        v = tw[k]
        P(f"  {k:5s} team-games {len(v):5d}: weight missing a team {sum(v) / len(v):.2f} | 3+ {sum(1 for x in v if x >= 3) / len(v) * 100:.0f}% | 5+ {sum(1 for x in v if x >= 5) / len(v) * 100:.0f}%"
          f" | offense only {sum(tw[k + ' off']) / len(v):.2f}")
    # ---- s2: the close
    P("")
    P("== S2. AT THE CLOSE: the side missing MORE of its regulars (known only after the game) against the no-vig close")
    for kind, st in (("BOWL", "3"), ("ORDINARY WEEK", "2")):
        cells = defaultdict(list)
        prof = defaultdict(list)
        atsp = defaultdict(list)
        for g in fin:
            if g["stype"] != st or g["season"] > 2025 or g["season"] < 2021:
                continue
            mh, ma = miss.get((g["id"], g["home"])), miss.get((g["id"], g["away"]))
            if not mh or not ma:
                continue
            ph = lib.nv(g["mlh"], g["mla"])
            for side, me, th, o, won, _ in lib.sides(g):
                mm, mt = (mh, ma) if side == "home" else (ma, mh)
                p = ph if side == "home" else 1 - ph
                gap = mm["w"] - mt["w"]
                tags = ["every side"]
                tags.append("missing 3+ MORE (weight)" if gap >= 3 else "missing 3+ LESS" if gap <= -3 else "about even")
                if gap >= 5:
                    tags.append("missing 5+ MORE")
                if mm["qb"] and not mt["qb"]:
                    tags.append("OUR QB sat, theirs played")
                if mt["qb"] and not mm["qb"]:
                    tags.append("THEIR QB sat, ours played")
                if 100 <= o <= 350:
                    tags += ["DOG +100..+350"] + ["DOG " + x for x in tags[1:2]]
                    if mm["w"] >= 3:
                        tags.append("DOG missing weight 3+ itself")
                    if mm["w"] <= 1:
                        tags.append("DOG missing 0-1 itself")
                if o < 0:
                    tags += ["FAV " + tags[1]]
                a = lib.ats(g, side)
                for tg in tags:
                    cells[tg].append((won, p))
                    prof[tg].append(lib.profit(won, lib.dec(o)))
                    if a is not None:
                        atsp[tg].append(a)
        P(f" {kind}")
        for tg in ("every side", "missing 3+ MORE (weight)", "missing 5+ MORE", "about even", "missing 3+ LESS", "OUR QB sat, theirs played",
                   "THEIR QB sat, ours played", "DOG +100..+350", "DOG missing 3+ MORE (weight)", "DOG about even", "DOG missing 3+ LESS",
                   "DOG missing weight 3+ itself", "DOG missing 0-1 itself", "FAV missing 3+ MORE (weight)", "FAV missing 3+ LESS"):
            line(tg, cells[tg], prof[tg])
            if atsp[tg] and tg in ("missing 3+ MORE (weight)", "missing 5+ MORE", "missing 3+ LESS", "OUR QB sat, theirs played"):
                v = atsp[tg]
                P(f"      ATS {sum(1 for x in v if x > 0)} of {len(v)} covered, {sum(v) / len(v) * 100:+.1f}%")
    # ---- s3: the move (the paid history)
    P("")
    P("== S3. THE MOVE: the paid history's first fair look inside 8 days -> the last look the day before -> the close (no-vig %, our side)")
    fb = lib.load_football("ncaaf")
    stype = {g["id"]: g["stype"] for g in fin}
    mv = defaultdict(list)
    dog = defaultdict(list)
    dogp = defaultdict(list)
    for r in fb:
        g = G.get(r["id"])
        if not g:
            continue
        kind = "BOWL" if g["stype"] == "3" else "REG"
        f1, l1 = lib.first_fair(r["ml"]), lib.last_look(r["ml"])
        if kind == "BOWL" and not f1 and r["ml"]:
            f1 = r["ml"][0]
        pc = lib.nv(g["mlh"], g["mla"])
        if f1:
            _, _, p1 = lib.ml_med(f1[1])
            mv[(kind, "|first -> close|")].append(abs(pc - p1) * 100)
        if l1:
            _, _, p2 = lib.ml_med(l1[1])
            mv[(kind, "|day before -> close|")].append(abs(pc - p2) * 100)
        mh, ma = miss.get((r["id"], r["home"])), miss.get((r["id"], r["away"]))
        for side, me, th, o, won, _ in lib.sides(g):
            pcs = pc if side == "home" else 1 - pc
            for nm, lk in (("first look", f1), ("day before", l1)):
                if not lk:
                    continue
                d, p = lib.side_ml(r, side, lk[1])
                am = lib.american(d)
                if 100 <= am <= 350:
                    dog[(kind, nm, "every dog")].append((won, p))
                    dogp[(kind, nm, "every dog")].append(lib.profit(won, d))
                    if mh and ma:
                        mm, mt = (mh, ma) if side == "home" else (ma, mh)
                        gap = mm["w"] - mt["w"]
                        tg = "dog missing 3+ MORE" if gap >= 3 else "dog missing 3+ LESS" if gap <= -3 else "dog about even"
                        dog[(kind, nm, tg)].append((won, p))
                        dogp[(kind, nm, tg)].append(lib.profit(won, d))
                        mv[(kind, nm + " -> close, " + tg)].append((pcs - p) * 100)
            if 100 <= o <= 350:
                dog[(kind, "close", "every dog")].append((won, pcs))
                dogp[(kind, "close", "every dog")].append(lib.profit(won, lib.dec(o)))
    for k in sorted(mv):
        v = sorted(mv[k])
        P(f"  {k[0]:5s} {k[1]:44s} n {len(v):5d} mean {sum(v) / len(v):+5.2f} pts  median {v[len(v) // 2]:+5.2f}  moved 4+ pts {sum(1 for x in v if abs(x) >= 4) / len(v) * 100:4.0f}%")
    P("")
    for k in sorted(dog):
        line(" | ".join(k), dog[k], dogp[k])
    # by season: every bowl dog at the close, the game files 2016-25 (the widest look)
    P("")
    P("== EVERY BOWL DOG +100..+350 AT THE CLOSE, the game files 2016-25 (and the favorite -150..-101)")
    for nm, lo, hi in (("dog +100..+350", 100, 350), ("dog +100..+199", 100, 199), ("dog +200..+350", 200, 350), ("small fav -150..-101", -150, -101)):
        rows, pr, bys = [], [], defaultdict(list)
        for g in fin:
            if g["stype"] != "3" or not g["neutral"]:
                continue
            ph = lib.nv(g["mlh"], g["mla"])
            for side, me, th, o, won, _ in lib.sides(g):
                if lo <= o <= hi:
                    rows.append((won, ph if side == "home" else 1 - ph))
                    pr.append(lib.profit(won, lib.dec(o)))
                    bys[g["season"]].append(pr[-1])
        line(nm + " (neutral-site postseason)", rows, pr)
        P("      by season: " + " ".join(f"{s}:{sum(v) / len(v) * 100:+.0f}%/{len(v)}" for s, v in sorted(bys.items())))
        h1 = [(w, p) for (w, p), g_ in zip(rows, rows)]
    open(os.path.join(HERE, "s1_s3_ncaaf_the_bowl_opt_out_who_sat_and_where_it_is_in_the_price_out.txt"), "w").write("\n".join(L) + "\n")


if __name__ == "__main__":
    random.seed(7)
    main()
