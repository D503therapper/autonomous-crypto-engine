"""12/7 daily studies S1-S4 - questions SPORTS_FINDINGS.md has never answered (checked first with seen.py).
Today's board check found the Seahawks' fill-in quarterback read as their starter the week the regular came back, so
S1 / S2 read the one quarterback state the earlier work never cut: THE REGULAR'S RETURN (the backup's 2nd start 10/8,
facing a known backup 10/18, the fresh change 10/30, the college change 10/14 + 11/7 and the two-quarterback game
11/26 are settled - the fill-in states are printed here only as the control beside it). S3 / S4 finish the 12/3-12/6
theme - the facts our own cards sell a pick with, put against the price: the 🐶 / 🏦 / 💸 "record as the favorite /
as the underdog this season" lines and the 💣 "big nights on the scoreboard" line were never read.
What a team did before tonight (no look-ahead; who starts at quarterback is known by the close, the price S1 / S2 use),
ESPN's close at its own juice, regular season, 2018-26 (train 2018-21 / held 2022-26). Cells fixed before the run.
  S1  NFL: THE REGULAR QUARTERBACK'S FIRST GAME BACK (and the second)
  S2  COLLEGE FOOTBALL: THE REGULAR QUARTERBACK'S FIRST GAME BACK (and the second)
  S3  EVERY LEAGUE: THE RECORD AS THE FAVORITE / AS THE UNDERDOG THIS SEASON (the card's 🐶 / 🏦 / 💸 lines)
  S4  EVERY LEAGUE: BIG NIGHTS ON THE SCOREBOARD LATELY (the card's 💣 line)
python results/studies/daily_1207/s_today.py [s1 s2 s3 s4]"""
import csv
import math
import os
import random
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib  # noqa: E402
import h  # noqa: E402
from core import LT, LH  # noqa: E402
import st  # noqa: E402

BANDS = (("dog +100..+350", 100, 350), ("small fav -150..-101", -150, -101), ("fav past -150", -100000, -151))
CELLS = []           # (study, cell, n, z, train roi, held roi) - every cell read today, for the family bar


class Rows:
    """One study's rows: every cell as WINS AGAINST THE NO-VIG CLOSE, the halves, ESPN's open, a price-matched placebo."""

    def __init__(self, O, study):
        self.O, self.study, self.c = O, study, defaultdict(list)

    def add(self, name, g, side):
        o = g["mlh"] if side == "home" else g["mla"]
        won = (g["hs"] > g["as"]) == (side == "home")
        p = lib.nv(g["mlh"], g["mla"])
        p = p if side == "home" else 1 - p
        oo = (g["oh"] if side == "home" else g["oa"]) if g.get("oh") and g.get("oa") else None
        self.c[name].append(dict(s=g["season"], o=o, won=won, p=p, oo=oo, ats=lib.ats(g, side)))

    def line(self, name, band, lo, hi, pool=None):
        rs = [r for r in self.c[name] if lo <= r["o"] <= hi]
        if len(rs) < 20:
            self.O.p(f"  {name[:70]:70s} {band:22s} n {len(rs):5d} -")
            return None
        n = len(rs)
        w = sum(r["won"] for r in rs)
        ex = sum(r["p"] for r in rs)
        var = sum(r["p"] * (1 - r["p"]) for r in rs)
        z = (w - ex) / math.sqrt(var)
        pr = [(r["s"], lib.profit(r["won"], lib.dec(r["o"]))) for r in rs]
        roi = sum(p for _, p in pr) / n

        def half(a, b):
            x = [p for s, p in pr if a <= s <= b]
            return (sum(x) / len(x), len(x)) if x else (None, 0)
        tr, he = half(LT[0], LT[1]), half(LH[0], LH[-1])
        op = [lib.profit(r["won"], lib.dec(r["oo"])) for r in rs if r["oo"] and lo - 60 <= r["oo"] <= hi + 150]
        up = sum(1 for s in sorted({s for s, _ in pr}) if sum(p for s2, p in pr if s2 == s) > 0)
        f = lambda x: f"{x[0] * 100:+6.1f}%/{x[1]}" if x[0] is not None else "-"    # noqa: E731
        self.O.p(f"  {name[:70]:70s} {band:22s} n {n:5d} won {w:5d} vs {ex:7.1f} (z {z:+.2f}) flat {roi * 100:+6.1f}% | train {f(tr)} held {f(he)}"
                 f" | {up} of {len({s for s, _ in pr})} seasons up | open " + (f"{sum(op) / len(op) * 100:+.1f}%/{len(op)}" if op else "-"))
        if not name.startswith("POOL"):
            CELLS.append((self.study, f"{name} | {band}", n, z, tr[0], he[0]))
        if pool and abs(z) >= 2.0:
            self.matched(name, pool, lo, hi, fade=z < 0)
        return z

    def matched(self, name, pool, lo, hi, n=2000, fade=True):
        rs = [r for r in self.c[name] if lo <= r["o"] <= hi]
        bins = defaultdict(list)
        for r in self.c[pool]:
            if lo <= r["o"] <= hi:
                bins[int(r["o"] // 25)].append(lib.profit(r["won"], lib.dec(r["o"])))
        need = defaultdict(int)
        for r in rs:
            need[int(r["o"] // 25)] += 1
        got = sum(lib.profit(r["won"], lib.dec(r["o"])) for r in rs) / len(rs)
        rnd, hit = random.Random(11), 0
        for _ in range(n):
            tot = 0.0
            for b, k in need.items():
                tot += sum(rnd.sample(bins[b], min(k, len(bins[b]))))
            v = tot / len(rs)
            hit += (v <= got) if fade else (v >= got)
        self.O.p(f"        price-matched placebo: {hit} of {n} random same-price sets did as {'badly' if fade else 'well'}")

    def ats(self, name):
        x = [(r["s"], r["ats"]) for r in self.c[name] if r["ats"] is not None]
        if len(x) < 20:
            return
        n = len(x)
        cov = sum(1 for _, p in x if p > 0)
        z = (cov - n / 2) / math.sqrt(n / 4)
        roi = sum(p for _, p in x) / n
        tr = [p for s, p in x if LT[0] <= s <= LT[1]]
        he = [p for s, p in x if LH[0] <= s <= LH[-1]]
        f = lambda v: f"{sum(v) / len(v) * 100:+6.1f}%/{len(v)}" if v else "-"    # noqa: E731
        self.O.p(f"  {name[:70]:70s} {'ATS':22s} n {n:5d} covered {cov:5d} ({cov / n * 100:.1f}%, z {z:+.2f}) flat {roi * 100:+6.1f}% | train {f(tr)} held {f(he)}")
        if not name.startswith("POOL"):
            CELLS.append((self.study, f"{name} | ATS", n, z, sum(tr) / len(tr) if tr else None, sum(he) / len(he) if he else None))

    def show(self, pool="POOL every side"):
        for k in sorted(self.c):
            if k.startswith("POOL") and k != pool:
                continue
            for band, lo, hi in BANDS:
                self.line(k, band, lo, hi, pool=None if k.startswith("POOL") else pool)
            if "nhl" not in self.study:              # (hockey's "spread" is the puck line - never a coin, never on the board)
                self.ats(k)


# ------------------------------------------------------------------ S1 / S2: the regular quarterback's return
def qb_states(lg):
    """{(gid, team): (state, games the regular missed)} - walk-forward within a season off the QB file (one row a
    team-game: the box score's top passer). REGULAR = the man with the most starts this season before tonight, 3+ of
    them (a tie: the one who started most recently). States, by who starts TONIGHT (known at the close):
      back1  the regular starts tonight and did not start the team's last game (his first game back)
      back2  the regular starts tonight, started the last game and not the one before it (his second game back)
      fill1  another man starts tonight and the regular started the last game (the first game without him - 10/30)
      fill2  another man starts tonight and the regular did not start the last game (the fill-in again - 10/8)
      set    the regular starts tonight and started the last two"""
    rows = list(csv.DictReader(open(os.path.join(lib.ROOT, "data", "sports", "players", f"{lg}.csv"))))
    rows.sort(key=lambda r: (r["start"], r["gid"]))
    hist, out = defaultdict(list), {}
    for r in rows:
        if r.get("role") != "QB":
            continue
        k = (lib.season(r["start"]), r["team"])
        prev = hist[k]
        if prev:
            cnt = defaultdict(int)
            for n in prev:
                cnt[n] += 1
            top = max(cnt.values())
            reg = next(n for n in reversed(prev) if cnt[n] == top)
            if top >= 3:
                me = r["player"]
                if me == reg:
                    if prev[-1] != reg:
                        miss = 0
                        for n in reversed(prev):
                            if n == reg:
                                break
                            miss += 1
                        out[(r["gid"], r["team"])] = ("back1", miss)
                    elif len(prev) >= 2 and prev[-2] != reg:
                        out[(r["gid"], r["team"])] = ("back2", 0)
                    else:
                        out[(r["gid"], r["team"])] = ("set", 0)
                else:
                    out[(r["gid"], r["team"])] = ("fill1" if prev[-1] == reg else "fill2", 0)
        prev.append(r["player"])
    return out


def qb_study(lg, tag, name):
    O = h.Out(tag, LT, LH)
    R = Rows(O, name)
    stt = qb_states(lg)
    fin = [g for g in st.priced(lg) if g["season"] >= 2018]
    O.p(f"{name}: priced regular-season games {len(fin)}; team-games with a state {sum(1 for g in fin for t in (g['home'], g['away']) if (g['id'], t) in stt)}")
    NM = {"back1": "the regular's FIRST GAME BACK", "back2": "the regular's SECOND game back",
          "fill1": "(control) the first game WITHOUT the regular", "fill2": "(control) the fill-in again"}
    for g in fin:
        for side, me, th in (("home", g["home"], g["away"]), ("away", g["away"], g["home"])):
            R.add("POOL every side", g, side)
            a, b = stt.get((g["id"], me)), stt.get((g["id"], th))
            if a and a[0] in NM:
                R.add(f"the team in {NM[a[0]]}", g, side)
                if a[0] == "back1":
                    R.add("the team in the regular's first game back, he missed ONE game" if a[1] == 1
                          else "the team in the regular's first game back, he missed 2+ games", g, side)
                    R.add("the team in the regular's first game back, at home" if side == "home"
                          else "the team in the regular's first game back, on the road", g, side)
            if b and b[0] in NM:
                R.add(f"the side FACING {NM[b[0]]}", g, side)
    R.show()
    O.save()


def s1():
    qb_study("nfl", "s1_nfl_the_regular_quarterbacks_first_game_back", "S1")


def s2():
    qb_study("ncaaf", "s2_ncaaf_the_regular_quarterbacks_first_game_back", "S2")


# ------------------------------------------------------------------ S3: the record as the favorite / the dog
ROLE_MIN = 4          # sports_breakdown_v24.ROLE_MIN - the card's own bar


def s3():
    """The card's own lines (sports_breakdown_v24 deep_facts 2): 🐶 our record as the dog when we won as many as we
    lost (4+ games); 🏦 our record as the favorite when we won twice as many as we lost; 💸 THEIR record as the
    favorite when they lost 45%+ (3+ losses) - said on a dog's card; 💸 THEIR record as the dog when they lost twice as
    many as they won (3+ losses) - said on a favorite's card. The role = the closing moneyline, this season's priced
    games before tonight."""
    for lg in ("nba", "nhl", "ncaab", "nfl", "ncaaf"):
        O = h.Out(f"s3_{lg}_the_record_as_the_favorite_or_the_dog", LT, LH)
        R = Rows(O, f"S3 {lg}")
        d1set = st.d1() if lg == "ncaab" else None
        fin = [g for g in st.priced(lg, d1set) if g["season"] >= 2018]
        rec = defaultdict(lambda: {"fav": [0, 0], "dog": [0, 0]})
        O.p(f"S3 {lg}: priced regular-season games {len(fin)}")
        for g in fin:
            hw = g["hs"] > g["as"]
            for side, me, th in (("home", g["home"], g["away"]), ("away", g["away"], g["home"])):
                R.add("POOL every side", g, side)
                o = g["mlh"] if side == "home" else g["mla"]
                a, b = rec[(g["season"], me)], rec[(g["season"], th)]
                if o > 0:                                              # a dog tonight
                    w, lo = a["dog"]
                    if w + lo >= ROLE_MIN and w >= lo:
                        R.add("🐶 OURS: we won as many as we lost as the dog this season", g, side)
                    if w + lo >= ROLE_MIN and w == 0:
                        R.add("(the mirror) we have not won as the dog this season, 4+ tries", g, side)
                    w, lo = b["fav"]
                    if w + lo >= ROLE_MIN and lo >= 3 and lo * 20 >= (w + lo) * 9:
                        R.add("💸 THEIRS: the favorite across lost 45%+ of its games as the favorite", g, side)
                    if w + lo >= ROLE_MIN and w >= 4 * lo:
                        R.add("(the mirror) the favorite across won 80%+ of its games as the favorite", g, side)
                else:                                                  # a favorite tonight
                    w, lo = a["fav"]
                    if w + lo >= ROLE_MIN and w >= 2 * lo:
                        R.add("🏦 OURS: we won twice as many as we lost as the favorite", g, side)
                    if w + lo >= ROLE_MIN and lo >= 3 and lo * 20 >= (w + lo) * 9:
                        R.add("(the mirror) we lost 45%+ of our games as the favorite", g, side)
                    w, lo = b["dog"]
                    if w + lo >= ROLE_MIN and lo >= 3 and lo >= 2 * w:
                        R.add("💸 THEIRS: the dog across lost twice as many as it won as the dog", g, side)
            for side, me in (("home", g["home"]), ("away", g["away"])):
                o, oo = (g["mlh"], g["mla"]) if side == "home" else (g["mla"], g["mlh"])
                if o == oo:
                    continue
                won = hw == (side == "home")
                rec[(g["season"], me)]["fav" if o < oo else "dog"][0 if won else 1] += 1
        R.show()
        O.save()


# ------------------------------------------------------------------ S4: big nights on the scoreboard
BIG = {"nba": 120, "nhl": 4, "nfl": 28, "ncaaf": 31, "ncaab": 80}     # sports_breakdown_v24.BIG_NIGHT


def s4():
    """The card's 💣 line: we scored the league's big number in 3+ of our last 5 games this season (every finished
    game counts, D1 games only in college hoops - the card's own rule). Also: 5 of 5, and the side FACING it."""
    for lg in ("nba", "nhl", "ncaab", "nfl", "ncaaf"):
        O = h.Out(f"s4_{lg}_big_nights_on_the_scoreboard", LT, LH)
        R = Rows(O, f"S4 {lg}")
        d1set = st.d1() if lg == "ncaab" else None
        last, state = defaultdict(list), {}
        for g in st.full(lg):
            if g["season"] < 2018:
                continue
            ok = d1set is None or (str(g["home"]) in d1set and str(g["away"]) in d1set)
            for t, mine in ((g["home"], g["hs"]), (g["away"], g["as"])):
                p = last[(g["season"], t)]
                if len(p) >= 5:
                    state[(g["id"], t)] = sum(1 for x in p[-5:] if x >= BIG[lg])
                if ok and g["stype"] == "2":
                    p.append(mine)
        fin = [g for g in st.priced(lg, d1set) if g["season"] >= 2018]
        O.p(f"S4 {lg}: priced regular-season games {len(fin)}; the big number {BIG[lg]}")
        tot = defaultdict(list)
        for g in fin:
            a, b = state.get((g["id"], g["home"])), state.get((g["id"], g["away"]))
            for side, me, th in (("home", a, b), ("away", b, a)):
                R.add("POOL every side", g, side)
                if me is not None and me >= 3:
                    R.add("💣 OURS: the big number in 3+ of our last 5", g, side)
                    if me == 5:
                        R.add("💣 OURS: the big number 5 games running", g, side)
                    if th is not None and th == 0:
                        R.add("💣 OURS 3+ of 5, and they have not hit it once in their last 5", g, side)
                if me is not None and me == 0:
                    R.add("(the mirror) we have not hit the big number in our last 5", g, side)
            if g["total"] is not None and a is not None and b is not None:
                k = "both teams 3+ of 5" if a >= 3 and b >= 3 else "one team 3+ of 5" if a >= 3 or b >= 3 else "neither"
                for nm, over in (("over", True), ("under", False)):
                    p = lib.tot_profit(g, over)
                    if p is not None:
                        tot[f"TOTAL {k}: {nm}"].append((g["season"], p))
                        tot[f"TOTAL every game: {nm}"].append((g["season"], p))
        R.show()
        for k in sorted(tot):
            x = tot[k]
            n = len(x)
            cov = sum(1 for _, p in x if p > 0)
            z = (cov - n / 2) / math.sqrt(n / 4)
            tr = [p for s, p in x if LT[0] <= s <= LT[1]]
            he = [p for s, p in x if LH[0] <= s <= LH[-1]]
            f = lambda v: f"{sum(v) / len(v) * 100:+6.1f}%/{len(v)}" if v else "-"    # noqa: E731
            O.p(f"  {k:70s} n {n:5d} won {cov:5d} ({cov / n * 100:.1f}%, z {z:+.2f}) flat {sum(p for _, p in x) / n * 100:+6.1f}% | train {f(tr)} held {f(he)}")
            if "every game" not in k:
                CELLS.append((f"S4 {lg}", k, n, z, sum(tr) / len(tr) if tr else None, sum(he) / len(he) if he else None))
        O.save()


def family():
    """The family bar: every cell read today counted together (Bonferroni at 5% two-sided)."""
    from statistics import NormalDist
    n = len(CELLS)
    if not n:
        return
    bar = NormalDist().inv_cdf(1 - 0.025 / n)
    lines = [f"cells read: {n}; by luck about {n * 0.0455:.0f} clear |z| 2; counted against all of them a cell needs |z| {bar:.2f}"]
    lines.append("(the fill-in CONTROL cells of S1 / S2 are counted and left off this list - who throws the most passes tonight is "
                 "partly decided by the game itself: the 10/14 look-ahead, settled)")
    lines.append("(the favorites past -150 are counted and left off it too: the engine never bets them, and the no-vig price runs "
                 "under a big favorite's real chance in every league - the POOL row shows it - so their z is read off the placebo)")
    for stn, cell, k, z, tr, he in sorted((c for c in CELLS if "(control)" not in c[1] and "fav past -150" not in c[1]),
                                          key=lambda c: -abs(c[3]))[:25]:
        both = tr is not None and he is not None and tr * he > 0
        lines.append(f"  z {z:+.2f}  n {k:5d}  {stn:9s} {cell[:95]:95s} train {'-' if tr is None else f'{tr * 100:+.1f}%'} held "
                     f"{'-' if he is None else f'{he * 100:+.1f}%'}{'' if both else '  (halves disagree)'}")
    by = defaultdict(int)
    for c in CELLS:
        by[c[0].split()[0]] += 1
    lines.append("by study: " + ", ".join(f"{k} {v}" for k, v in sorted(by.items())))
    print("\n".join(lines))
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "family_out.txt"), "w").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    for w in sys.argv[1:] or ["s1", "s2", "s3", "s4"]:
        globals()[w]()
    family()
