"""12/6 daily studies - NEW reads (each checked against SPORTS_FINDINGS.md with seen.py first). Every cell is fixed
before the run; the close is ESPN's close at its own juice, regular season, nothing from after the game.

  s1   NCAAB   THE EFFICIENCY READ WITH A NON-D1 BLOWOUT IN IT (yesterday's two lost 🔍 gap plays: Lindenwood read
               74.9% against a no-vig 47.8% with a 120-46 and a 115-44 over two non-D1 schools in its season). The
               11/8 note says "the efficiency model already handled it (the small-school prior, blow_cap 30)" - never
               measured. (a) the read's own miss (real margin minus the read's margin) in D1 games for a team with
               a 40+ win over a non-D1 school behind it, (b) the gap play's shape and the "ratings back the dog"
               shape with / without one, against the no-vig close.  (11/21 S2 cut the dog SLOT's ROI by the count of
               non-D1 games - this is the read itself and the gap play.)
  s1b  NCAAB   the same walk with the non-D1 games LEFT OUT of the fit - is that read closer to what happens?
  s2   NCAAB / NBA   THE CASE EDGE AGAINST THE PRICE - the matchup lines the cards lead with since 11/24
               (sports_card_sell.case_edges: our strength against their weakness on the same thing - shooting, the
               defense, threes, the arc, turnovers, the glass, the line, the paint, the break), rebuilt walk-forward
               off the team boxes exactly as the card builds them: does a side WITH one beat its price?

python results/studies/daily_1206/s_today.py [s1 s1b s2]"""
import math
import os
import sys
import time
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib  # noqa: E402
import h  # noqa: E402
from core import LT, LH, BT, BH  # noqa: E402
import st  # noqa: E402
import sf  # noqa: E402
import sports_data as sd  # noqa: E402
import sports_cbb_eff as ce  # noqa: E402
import sports_card_sell as cs  # noqa: E402

BIG = 40          # a "blowout": a win by 40+ over a non-D1 school
GAP = 0.15        # the gap play: the read 15+ points over the no-vig price
GAMES = 4         # both teams 4+ games in (the gap play's gate)


# ------------------------------------------------------------------ the walk-forward efficiency read
def eff_walk(games, d1, drop_nond1=False, seasons=range(2018, 2027)):
    """{gid: (the read's home margin, p_home)} for every D1-vs-D1 final, each read from the games finished on EARLIER
    nights only (sports_cbb_eff.ratings' own chain: six seasons of priors, then this season's fit a night at a time).
    drop_nond1: the fits never see a game with a non-D1 school in it (the prior seasons too)."""
    tag = "eff_nd1" if drop_nond1 else "eff_all"
    cache = os.path.join(lib.CACHE, f"_{tag}.pkl")
    import pickle
    if os.path.exists(cache):
        return pickle.load(open(cache, "rb"))
    fin = ce._finals_rows(games)
    if drop_nond1:
        fin = [r for r in fin if r["home"] in d1 and r["away"] in d1]
    box = ce.load_box()
    by = defaultdict(list)
    for r in fin:
        by[r["season"]].append(r)
    out = {}
    t0 = time.time()
    for s in seasons:
        prev = prev2 = None
        for ss in range(s - ce.SEASONS_BACK, s):
            rows_s = by.get(ss, [])
            teams = sorted({r["home"] for r in rows_s} | {r["away"] for r in rows_s})
            cmap = ce.conferences(by.get(ss - 1, []))
            po, pd, pt, known, hfa0, mu_g, t_g = ce._prior(prev, prev2, cmap, teams)
            if not rows_s:
                prev2, prev = prev, None
                continue
            last = max(r["night"] for r in rows_s) + 1
            f = ce._fit(rows_s, teams, po, pd, pt, known, hfa0, mu_g, t_g, last, box, final=True)
            prev2, prev = prev, dict(teams={t: (f["O"][t], f["D"][t], f["tt"][t], f["n"].get(t, 0)) for t in teams},
                                     mu=f["mu"], T0=f["T0"], hfa=f["hfa"])
        rows_s = by.get(s, [])
        teams = sorted({r["home"] for r in rows_s} | {r["away"] for r in rows_s})
        cmap = ce.conferences(by.get(s - 1, []))
        po, pd, pt, known, hfa0, mu_g, t_g = ce._prior(prev, prev2, cmap, teams)
        nights = defaultdict(list)
        for r in rows_s:
            if r["home"] in d1 and r["away"] in d1:
                nights[r["night"]].append(r)
        for nt in sorted(nights):
            f = ce._fit(rows_s, teams, po, pd, pt, known, hfa0, mu_g, t_g, nt, box)
            f["prior"] = (prev, po, pd, pt)
            for r in nights[nt]:
                oh, dh, th = ce._team(f, r["home"])
                oa, da, ta = ce._team(f, r["away"])
                v = 0.0 if r["neutral"] else 1.0
                eh = f["mu"] + oh - da + f["hfa"] * v
                ea = f["mu"] + oa - dh - f["hfa"] * v
                m = (f["T0"] + th + ta) * (eh - ea) / 100
                out[r["id"]] = (m, 1 / (1 + math.exp(-(ce.CAL[0] + ce.CAL[1] * m))))
        print(f"   {tag} season {s}: {len(nights)} nights, {len(out)} reads so far, {time.time() - t0:.0f}s", flush=True)
    os.makedirs(lib.CACHE, exist_ok=True)
    pickle.dump(out, open(cache, "wb"))
    return out


def nond1_log(games, d1):
    """{(gid, team): (games in, [margins of its non-D1 games so far this season])} before each final."""
    hist, out = defaultdict(lambda: [0, []]), {}
    for r in ce._finals_rows(games):
        for t, o, mar in ((r["home"], r["away"], r["hs"] - r["as_"]), (r["away"], r["home"], r["as_"] - r["hs"])):
            k = (r["season"], t)
            out[(r["id"], t)] = (hist[k][0], list(hist[k][1]))
        for t, o, mar in ((r["home"], r["away"], r["hs"] - r["as_"]), (r["away"], r["home"], r["as_"] - r["hs"])):
            k = (r["season"], t)
            hist[k][0] += 1
            if o not in d1 and t in d1:
                hist[k][1].append(mar)
    return out


def ms(xs):
    n = len(xs)
    if n < 2:
        return "-"
    m = sum(xs) / n
    sd_ = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))
    return f"{m:+.2f} pts (z {m / (sd_ / math.sqrt(n)):+.1f}) on {n}"


def s1(drop=False):
    games = sd.load_games("ncaab")
    d1 = {str(t) for t in st.d1()}
    reads = eff_walk(games, d1, drop_nond1=drop)
    nd = nond1_log(games, d1)
    tag = "s1b_ncaab_the_read_without_the_non_d1_games" if drop else "s1_ncaab_the_read_with_a_non_d1_blowout_in_it"
    O = h.Out(tag, LT, LH)
    cells = 0
    # (a) the read's own miss, from the flagged team's side
    fin = {r["id"]: r for r in ce._finals_rows(games)}
    miss = defaultdict(list)
    err_all = defaultdict(list)
    for gid, (m, p) in reads.items():
        r = fin[gid]
        if r["stype"] != "2":
            continue
        act = r["hs"] - r["as_"]
        gh, bh = nd[(gid, r["home"])]
        ga, ba = nd[(gid, r["away"])]
        if min(gh, ga) < GAMES:
            continue
        half = "train" if r["season"] <= LT[1] else "held"
        err_all[("every D1 game, both 4+ in", half)].append((abs(act - m), -(math.log(p) if act > 0 else math.log(1 - p))))
        fh, fa = sum(1 for x in bh if x >= BIG), sum(1 for x in ba if x >= BIG)
        sh, sa = sum(1 for x in bh if x < 10), sum(1 for x in ba if x < 10)
        for mine, theirs, res, g_in, scare, scare_o in ((fh, fa, act - m, gh, sh, sa), (fa, fh, m - act, ga, sa, sh)):
            if mine and not theirs:
                k = "a 40+ non-D1 win behind this team, none behind the other"
                miss[(k, "all")].append(res)
                miss[(k, half)].append(res)
                miss[(k, "its games 5-12" if g_in < 12 else "its games 13+")].append(res)
                miss[(k, "one such win" if mine == 1 else "two or more")].append(res)
                err_all[("a 40+ non-D1 win behind one team only", half)].append(
                    (abs(act - m), -(math.log(p) if act > 0 else math.log(1 - p))))
            if not mine and not theirs:
                miss[("neither team has one", "all")].append(res)
            if scare and not scare_o and not mine and not theirs:
                k = "a non-D1 game won by under 10 (or lost) behind this team, none behind the other"
                miss[(k, "all")].append(res)
                miss[(k, half)].append(res)
    O.p("(a) the read's miss - the real margin minus the read's margin, from the named team's side (minus = the read was too high on it)")
    for k in sorted(miss):
        O.p(f"   {k[0]:<86} {k[1]:<16} {ms(miss[k])}")
        cells += 1
    O.p("    the read against what happened: mean miss in points / log loss")
    for k in sorted(err_all):
        v = err_all[k]
        O.p(f"   {k[0]:<50} {k[1]:<6} miss {sum(x[0] for x in v) / len(v):.3f}  log loss {sum(x[1] for x in v) / len(v):.4f} on {len(v)}")
    # (b) against the price
    R = sf.Rows(O)
    pool = "POOL every D1 dog side, both 4+ in"
    names = []
    for g in st.priced("ncaab", d1):
        rd = reads.get(g["id"])
        if not rd:
            continue
        gh, bh = nd.get((g["id"], str(g["home"])), (0, []))
        ga, ba = nd.get((g["id"], str(g["away"])), (0, []))
        if min(gh, ga) < GAMES:
            continue
        nvh = lib.nv(g["mlh"], g["mla"])
        for side, pr, nvp, mine, theirs in (("home", rd[1], nvh, bh, ba), ("away", 1 - rd[1], 1 - nvh, ba, bh)):
            R.add(pool, g, side)
            big = any(x >= BIG for x in mine)
            big_o = any(x >= BIG for x in theirs)
            tags = []
            if pr >= 0.5 and pr - nvp >= GAP:
                tags.append("the gap play's shape (the read 50%+ and 15+ over the no-vig)")
                tags.append("the gap shape, " + ("a 40+ non-D1 win behind the dog" if big else "no 40+ non-D1 win behind the dog"))
                if big and not big_o:
                    tags.append("the gap shape, a 40+ non-D1 win behind the dog and none behind the favorite")
                tags.append("the gap shape, the gap " + ("15-25" if pr - nvp < 0.25 else "25+"))
            if pr >= 0.5:
                tags.append("the ratings back the dog (the read 50%+), " + ("a 40+ non-D1 win behind it" if big else "none"))
            if big and not big_o:
                tags.append("any dog with a 40+ non-D1 win behind it, none behind the favorite")
            if big_o and not big:
                tags.append("any dog facing a team with a 40+ non-D1 win behind it, none behind the dog")
            for nm in tags:
                R.add(nm, g, side)
                if nm not in names:
                    names.append(nm)
    O.p("\n(b) dogs +100..+350 against the no-vig close")
    R.line(pool, 100, 350)
    for nm in names:
        n = sum(1 for r in R.c[nm] if 100 <= r["o"] <= 350)
        if n >= 25:
            R.line(nm, 100, 350, pool=pool if n >= 60 else None)
            cells += 1
    O.p(f"cells: {cells}")
    O.save()


# ------------------------------------------------------------------ S2 the case edge against the price
def s2():
    for lg, d1on, minn in (("ncaab", True, 5), ("nba", False, 5)):
        d1 = {str(t) for t in st.d1()} if d1on else None
        box = cs.load(lg)
        rd = cs._READ[lg]
        hist = defaultdict(list)
        flags = {}
        games = sd.load_games(lg)
        fins = sorted((g for g in games.values() if g.get("status") == "final" and str(g.get("stype") or "2") == "2"),
                      key=lambda g: g["start"])

        def prof(rows):
            if len(rows) < minn:
                return None
            out = {"n": len(rows), "pf": sum(r[2] for r in rows), "pa": sum(r[3] for r in rows)}
            for k in rows[0][0]:
                mv, ov = [r[0].get(k) for r in rows], [r[1].get(k) for r in rows]
                if any(x is None for x in mv) or any(x is None for x in ov):
                    continue
                out[k], out["o_" + k] = sum(mv), sum(ov)
            return out
        for g in fins:
            hm, aw = str(g["home"]), str(g["away"])
            if d1 is not None and (hm not in d1 or aw not in d1):
                continue
            s = lib.season(g["start"])
            ph, pa = prof(hist[(s, hm)]), prof(hist[(s, aw)])
            if ph and pa:
                eh = [e[0] for e in cs.case_edges(lg, "U", "T", ph, pa, "d1" if d1on else "", every=True)]
                ea = [e[0] for e in cs.case_edges(lg, "U", "T", pa, ph, "d1" if d1on else "", every=True)]
                for side, mine, theirs in (("home", eh, ea), ("away", ea, eh)):
                    t = [f"the card's edge: {k}" for k in mine]
                    if mine:
                        t.append("the card would lead with an edge (1+)")
                    if len(mine) >= 2:
                        t.append("two or more edges")
                    if mine and not theirs:
                        t.append("an edge for this side and none for the other")
                    if len(mine) - len(theirs) >= 2:
                        t.append("two more edges than the other side")
                    if not mine and not theirs:
                        t.append("no edge either way (the control)")
                    flags[(g["id"], side)] = t
            b = box.get(g["id"])
            if b and len(b) == 2 and hm in b and aw in b:
                mh, ma = rd(b[hm]), rd(b[aw])
                try:
                    hs, as_ = float(g["home_score"]), float(g["away_score"])
                except (KeyError, TypeError, ValueError):
                    continue
                if mh and ma:
                    hist[(s, hm)].append((mh, ma, hs, as_))
                    hist[(s, aw)].append((ma, mh, as_, hs))
        sf.LT, sf.LH = BT, BH
        run_s2(f"s2_{lg}_the_case_edge_against_the_price", lg, flags, d1)


def run_s2(tag, lg, flags, d1):
    O = h.Out(tag, BT, BH)
    R = sf.Rows(O)
    pool = "POOL every side, both teams read"
    names = []
    for g in st.priced(lg, d1):
        for side in ("home", "away"):
            t = flags.get((g["id"], side))
            if t is None:
                continue
            R.add(pool, g, side)
            for nm in t:
                R.add(nm, g, side)
                if nm not in names:
                    names.append(nm)
    cells = 0
    for lo, hi, word in ((100, 350, "dog +100..+350"), (-150, -101, "small fav -150..-101")):
        O.p(f"\n== {word}")
        R.line(pool, lo, hi)
        for nm in sorted(names):
            n = sum(1 for r in R.c[nm] if lo <= r["o"] <= hi)
            if n >= 25:
                R.line(nm, lo, hi, pool=pool if n >= 60 else None)
                cells += 1
    O.p("\n== against the spread")
    for nm in [pool] + sorted(names):
        R.ats(nm)
        cells += 1
    O.p(f"cells: {cells}")
    O.save()


if __name__ == "__main__":
    todo = sys.argv[1:] or ["s1", "s1b", "s2"]
    for nm in todo:
        print(f"\n######## {nm}", flush=True)
        if nm == "s1":
            s1()
        elif nm == "s1b":
            s1(drop=True)
        elif nm == "s2":
            s2()
