"""11/28 daily studies - the controls on what S1 / S2 / S5 showed.
  s1  college hoops: the dog the book's FIRST-HALF moneyline likes LESS than its full-game price says - is it the price
      (longer dogs lose more)? The lean ranked INSIDE each 25-cent price bin, the fifths (a dose?), a price-matched
      placebo, by floor, by price band, at ESPN's open, the favorite across it, and how often the 8 AM file holds it.
  s2  NHL: the dog off a 4-point night - is it just "scored 5+ last game" (11/20: -12.6% on 629)?
  s5  NFL: the slow team's dog - the fifths (a dose?), price-matched.
python results/studies/daily_1128/s_follow.py [s1 s2 s5]"""
import os
import random
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib  # noqa: E402
import h  # noqa: E402
import s_today as st  # noqa: E402
from core import teambox, ranked, BT, BH  # noqa: E402
import sports_data as sd  # noqa: E402


def pbin(o):
    return int(o // 25)


def matched(O, name, rows, pool, n=2000, seed=11, fade=True):
    """Price-matched placebo: the same number of rows out of each 25-cent price bin of `pool` ((odds, profit) pairs)."""
    by = defaultdict(list)
    for o, p in pool:
        by[pbin(o)].append(p)
    need = defaultdict(int)
    for o, _ in rows:
        need[pbin(o)] += 1
    got = sum(p for _, p in rows) / len(rows)
    rnd = random.Random(seed)
    hit = 0
    for _ in range(n):
        s = sum(sum(rnd.sample(by[b], k)) for b, k in need.items())
        m = s / len(rows)
        hit += (m <= got) if fade else (m >= got)
    exp = sum(sum(by[b]) / len(by[b]) * k for b, k in need.items()) / len(rows)
    O.p(f"  price-matched placebo {name}: {hit} of {n} as {'bad' if fade else 'good'} (cell {got*100:+.1f}% on {len(rows)}, "
        f"the same prices earn {exp*100:+.1f}%)")
    return hit


def s1(lg="ncaab"):
    G = sd.load_games(lg)
    fin = [g for g in lib.finals(lg) if g["stype"] == "2" and g["season"] >= 2021]
    rows = []
    for g in fin:
        x = G.get(g["id"]) or {}
        a, b = lib.num(x.get("h1_ml_home")), lib.num(x.get("h1_ml_away"))
        if not a or not b or abs(a) < 100 or abs(b) < 100:
            continue
        rows.append((g, st.logit(lib.nv(g["mlh"], g["mla"])), st.logit(lib.nv(a, b))))
    tr = [(f, hf) for g, f, hf in rows if BT[0] <= g["season"] <= BT[1]]
    k = sum(f * hf for f, hf in tr) / sum(f * f for f, _ in tr)
    O = h.Out(f"s1b_{lg}_first_half_lean_controls", BT, BH)
    O.p(f"S1b - {lg.upper()}: THE DOG THE FIRST HALF LIKES LESS - the controls (k = {k:.3f}, the train seasons)")
    dogs = []                                   # (g, side, odds, profit, lean of this side, where, open odds)
    for g, f, hf in rows:
        r = hf - k * f
        for side, team, opp, o, won, _ in lib.sides(g):
            if 100 <= o <= 350:
                dogs.append({"g": g, "side": side, "o": o, "p": lib.profit(won, lib.dec(o)), "r": r if side == "home" else -r,
                             "w": st.where(g, side), "oo": g["oh"] if side == "home" else g["oa"], "won": won})
    # the lean's fifths INSIDE each 25-cent price bin, cut on the train seasons only
    cut = {}
    for b in sorted({pbin(d["o"]) for d in dogs}):
        v = sorted(d["r"] for d in dogs if pbin(d["o"]) == b and d["g"]["season"] <= BT[1])
        cut[b] = [v[int(q * (len(v) - 1))] for q in (0.2, 0.4, 0.6, 0.8)] if len(v) >= 50 else None
    for d in dogs:
        c = cut.get(pbin(d["o"]))
        d["q"] = None if not c else sum(1 for x in c if d["r"] > x)          # 0 = likes it least .. 4 = likes it most
    O.p("the lean's fifths INSIDE each 25-cent price bin (cut on the train seasons): 0 = the first half likes the dog LEAST")
    for q in range(5):
        for s_, y, p_ in [(d["g"]["season"], q, d["p"]) for d in dogs if d["q"] == q]:
            O.add(f"DOG fifth {y} (inside its price bin)", s_, p_)
    for d in dogs:
        s_ = d["g"]["season"]
        O.add("DOG every one with a first-half price", s_, d["p"])
        if d["q"] == 0:
            O.add(f"DOG fifth 0, {d['w']}", s_, d["p"])
            O.add(f"DOG fifth 0, {'+100..+150' if d['o'] <= 150 else '+151..+250' if d['o'] <= 250 else '+251..+350'}", s_, d["p"])
            if d["oo"] and 100 <= d["oo"] <= 400:
                O.add("DOG fifth 0, at ESPN's open", s_, lib.profit(d["won"], lib.dec(d["oo"])))
        if d["q"] == 4:
            O.add(f"DOG fifth 4, {d['w']}", s_, d["p"])
        if d["oo"] and 100 <= d["oo"] <= 400:
            O.add("DOG every one, at ESPN's open", s_, lib.profit(d["won"], lib.dec(d["oo"])))
        if d["q"] is not None and d["q"] >= 1:
            O.add("DOG fifths 1-4 (everything but the bottom)", s_, d["p"])
    # the same fifths INSIDE price bin x floor (the lean runs with the floor: the bottom fifth is mostly road dogs)
    cut2 = {}
    for key in sorted({(pbin(d["o"]), d["w"]) for d in dogs}):
        v = sorted(d["r"] for d in dogs if (pbin(d["o"]), d["w"]) == key and d["g"]["season"] <= BT[1])
        cut2[key] = [v[int(q * (len(v) - 1))] for q in (0.2, 0.4, 0.6, 0.8)] if len(v) >= 40 else None
    import json                                 # (the table sports_h1_lean.CUTS is copied from: the 60% point of each cell)
    json.dump({f"{b}|{w}": round(c[2], 4) for (b, w), c in sorted(cut2.items()) if c},
              open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"s1b_{lg}_cuts.json"), "w"), indent=0)
    mv = []
    for d in dogs:
        c = cut2.get((pbin(d["o"]), d["w"]))
        d["q2"] = None if not c else sum(1 for x in c if d["r"] > x)
        s_ = d["g"]["season"]
        if d["q2"] is None:
            continue
        half = "top two fifths" if d["q2"] >= 3 else "bottom three fifths"
        O.add(f"DOG2 fifth {d['q2']} (inside its price bin AND floor)", s_, d["p"])
        O.add(f"DOG2 {half} (bin AND floor)", s_, d["p"])
        O.add(f"DOG2 {half}, {d['w']}", s_, d["p"])
        band = "+100..+150" if d["o"] <= 150 else "+151..+250" if d["o"] <= 250 else "+251..+350"
        O.add(f"DOG2 {half}, {band}", s_, d["p"])
        g = d["g"]
        if d["oo"] and 100 <= d["oo"] <= 400 and g["oh"] and g["oa"]:
            O.add(f"DOG2 {half}, at ESPN's open", s_, lib.profit(d["won"], lib.dec(d["oo"])))
            po, pc = lib.nv(g["oh"], g["oa"]), lib.nv(g["mlh"], g["mla"])
            drift = (pc - po) if d["side"] == "home" else (po - pc)            # + = the money came TO this dog
            mv.append((d["r"], drift))
            k3 = "came to it 1.5+" if drift >= 0.015 else "left it 1.5+" if drift <= -0.015 else "sat still"
            O.add(f"DOG2 {half}, the full-game price {k3} since the open", s_, d["p"])
    O.show()
    if len(mv) > 50:
        n = len(mv)
        mx, my = sum(a for a, _ in mv) / n, sum(b for _, b in mv) / n
        cov = sum((a - mx) * (b - my) for a, b in mv)
        va, vb = sum((a - mx) ** 2 for a, _ in mv), sum((b - my) ** 2 for _, b in mv)
        O.p(f"the lean against the full-game price's move since ESPN's open: corr {cov / (va * vb) ** 0.5:+.3f} on {n} dogs")
    pool = [(d["o"], d["p"]) for d in dogs]
    matched(O, "top two fifths (bin AND floor)", [(d["o"], d["p"]) for d in dogs if d.get("q2") is not None and d["q2"] >= 3], pool, fade=False)
    matched(O, "bottom three fifths (bin AND floor)", [(d["o"], d["p"]) for d in dogs if d.get("q2") is not None and d["q2"] <= 2], pool)
    matched(O, "fifth 0 (inside its bin)", [(d["o"], d["p"]) for d in dogs if d["q"] == 0], pool)
    matched(O, "fifth 0, held seasons only", [(d["o"], d["p"]) for d in dogs if d["q"] == 0 and d["g"]["season"] >= BH[0]],
            [(d["o"], d["p"]) for d in dogs if d["g"]["season"] >= BH[0]])
    matched(O, "fifth 4 (inside its bin)", [(d["o"], d["p"]) for d in dogs if d["q"] == 4], pool, fade=False)
    # the favorite across a fifth-0 dog; how often the file holds a first-half price
    seen = defaultdict(lambda: [0, 0])
    for g in fin:
        x = G.get(g["id"]) or {}
        seen[g["season"]][0] += 1
        seen[g["season"]][1] += bool(lib.num(x.get("h1_ml_home")) and lib.num(x.get("h1_ml_away")))
    O.p("games with a first-half moneyline / priced games, by season: " + "  ".join(f"{s} {b}/{a}" for s, (a, b) in sorted(seen.items())))
    O.save()


def s2():
    lg = "nhl"
    bx = lib.box_rows(lg)

    def feat(p, t, o):
        rows = (bx.get(p["id"]) or {}).get(str(t))
        if not rows:
            return None
        best = 0
        for r in rows:
            if r["group"] in ("forwards", "defenses"):
                best = max(best, (lib.num(r["st"].get("goals")) or 0) + (lib.num(r["st"].get("assists")) or 0))
        gf = p["hs"] if p["home"] == t else p["as"]
        return {"p": best, "gf": gf}
    fin, rk = st.spot(lg, feat, 5)
    O = h.Out("s2b_nhl_four_point_night_controls", BT, BH)
    O.p("S2b - NHL: THE DOG OFF A 4-POINT NIGHT - is it the man or the scoreboard? (the team's goals in that last game)")
    pool, cell = [], []
    for g in fin:
        for side, team, opp, o, won, _ in lib.sides(g):
            me = rk.get((g["id"], team))
            if not me or not 100 <= o <= 350:
                continue
            pr, s_ = lib.profit(won, lib.dec(o)), g["season"]
            O.add("DOG every one with a last-game box", s_, pr)
            gb = "scored 0-3" if me["gf"] <= 3 else "scored 4" if me["gf"] == 4 else "scored 5" if me["gf"] == 5 else "scored 6+"
            O.add(f"DOG {gb} last game", s_, pr)
            O.add(f"DOG {gb} last game, {'a 4-point man' if me['p'] >= 4 else 'nobody with 4 points'}", s_, pr)
            if me["gf"] >= 5:
                O.add(f"DOG scored 5+ last game, {'a 4-point man' if me['p'] >= 4 else 'nobody with 4 points'}", s_, pr)
                pool.append((o, pr))
                if me["p"] >= 4:
                    cell.append((o, pr))
            O.add(f"DOG best man had {int(min(me['p'], 5))}{'+' if me['p'] >= 5 else ''} points last game", s_, pr)
    O.show()
    if cell:
        matched(O, "a 4-point man, among dogs that scored 5+", cell, pool)
    O.save()


def s5():
    lg = "nfl"
    fin, allf, _ = st.sets(lg)
    bx = st.fbox(lg)

    def counters(g, t, o):
        b = bx.get(g["id"]) or {}
        me, op = b.get(str(t)), b.get(str(o))
        if not me or not op or not me["plays"] or not op["plays"] or not me["secs"]:
            return None
        return {"plays": me["plays"], "secs": me["secs"], "opl": op["plays"]}

    def feats(s, n):
        return {"spp": s["secs"] / s["plays"], "plays": s["plays"] / n, "top": s["secs"] / n}
    rk = ranked(allf, counters, feats, 4, minteams=20)
    O = h.Out("s5b_nfl_slow_team_controls", BT, BH)
    O.p("S5b - NFL: THE SLOW TEAM'S DOG - the fifths of seconds a play (0 = fastest), of plays a game, of time of possession")
    pool = defaultdict(list)
    for g in fin:
        a, b = rk.get((g["id"], g["home"])), rk.get((g["id"], g["away"]))
        if not a or not b:
            continue
        for side, team, opp, o, won, _ in lib.sides(g):
            me = a if side == "home" else b
            s_ = g["season"]
            at = lib.ats(g, side)
            for key, nm in (("spp", "seconds a play"), ("plays", "plays a game"), ("top", "time of possession")):
                q = min(4, int(me[key][1] * 5))
                O.add(f"ATS fifth {q} of {nm}", s_, at)
                if 100 <= o <= 350:
                    pr = lib.profit(won, lib.dec(o))
                    O.add(f"DOG fifth {q} of {nm}", s_, pr)
                    pool[(key, q)].append((o, pr))
    O.show()
    alld = pool[("spp", 0)] + pool[("spp", 1)] + pool[("spp", 2)] + pool[("spp", 3)] + pool[("spp", 4)]
    matched(O, "the slowest fifth's dog", pool[("spp", 4)], alld)
    matched(O, "the fastest fifth's dog", pool[("spp", 0)], alld)
    O.save()


if __name__ == "__main__":
    RUN = {"s1": s1, "s1nfl": lambda: s1("nfl"), "s1ncaaf": lambda: s1("ncaaf"), "s2": s2, "s5": s5}
    for a in sys.argv[1:] or ["s1", "s2", "s5"]:
        RUN[a]()
