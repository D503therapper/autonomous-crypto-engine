"""12/1 daily studies - ten NEW reads (each checked against SPORTS_FINDINGS.md with seen.py first). Every cell is fixed
before the run; the close is ESPN's close at its own juice, regular season, nothing from after the game.

  s1   NBA      the side on the SECOND NIGHT of a back-to-back at the MORNING price (the board's 8 AM number) against
                the close - the 11/30 Nuggets +105 (three starters sat an hour before the tip, closed +154)
  s2   NBA/NHL  the ALTITUDE HANGOVER - the first game after a road game in Denver / Salt Lake City
  s3   NCAAB    the same for a college team's first game after a road game 4,600 ft+ up
  s4   NBA      the PACE HANGOVER - the game after facing a top-fifth pace team (the side and the total)
  s5   NHL      the HIT HANGOVER - the game after facing a top-fifth hitting team
  s6   NBA      the LAST GAME BEFORE TIME OFF (3+ days with no game after tonight)
  s7   NHL      the same
  s8   NFL      the game BEFORE the bye
  s9   NCAAB    the last game before a 7+ day break (the exam break's front door)
  s10  NCAAB    the pace hangover in college (the game inside 3 days of facing a top-fifth tempo team)

python results/studies/daily_1201/s_today.py [s1 ... s10]"""
import math
import os
import random
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib  # noqa: E402
import h  # noqa: E402
import core  # noqa: E402
from core import LT, LH, BT, BH  # noqa: E402
import st  # noqa: E402
import sf  # noqa: E402

ts = st.ts
B2B = 29.0
HIGH = {"nba": {"Nuggets", "Jazz"}, "nhl": {"Avalanche", "Mammoth", "Utah Hockey Club", "Utah"}}


def hours(a, b):
    return (ts(b["start"]) - ts(a["start"])) / 3600.0


def nexts(lg):
    """{(gid, team): the team's NEXT game this season} - the schedule is known before the game (no look-ahead)."""
    nxt, out = {}, {}
    for g in reversed(st.full(lg)):
        for t in (g["home"], g["away"]):
            n = nxt.get((g["season"], t))
            if n:
                out[(g["id"], t)] = n
            nxt[(g["season"], t)] = g
    return out


def sides(g):
    return (("home", g["home"], g["away"]), ("away", g["away"], g["home"]))


def run_rows(tag, lg, flags, d1set=None, pool="POOL every side", bands=((100, 350, "dog +100..+350"), (-150, -101, "small fav -150..-101")),
             tot=None, train=LT, held=LH):
    """flags(g, side, me, th) -> [cell names]. Each cell: wins against the no-vig close, flat, train / held, ESPN's
    open, every season, a price-matched placebo; the ATS line; tot(g) -> [names] for the total."""
    O = h.Out(tag, train, held)
    R = sf.Rows(O)
    names = []
    for g in st.priced(lg, d1set):
        for side, me, th in sides(g):
            R.add(pool, g, side)
            for nm in flags(g, side, me, th) or ():
                R.add(nm, g, side)
                if nm not in names:
                    names.append(nm)
        O.add("TOTAL BASE every game: over", g["season"], lib.tot_profit(g, True))
        O.add("TOTAL BASE every game: under", g["season"], lib.tot_profit(g, False))
        for nm in (tot(g) if tot else ()) or ():
            O.add(f"TOTAL {nm}: over", g["season"], lib.tot_profit(g, True))
            O.add(f"TOTAL {nm}: under", g["season"], lib.tot_profit(g, False))
    for lo, hi, word in bands:
        O.p(f"\n== {word}")
        R.line(pool, lo, hi)
        for nm in names:
            n = sum(1 for r in R.c[nm] if lo <= r["o"] <= hi)
            if n >= 25:
                R.line(nm, lo, hi, pool=pool if n >= 60 else None)
    O.p("\n== against the spread")
    for nm in [pool] + names:
        R.ats(nm)
    O.p("\n== the total")
    O.show(prefix="TOTAL")
    O.save()
    return O, R


# ------------------------------------------------------------------ S1 the second night at the morning price
def early_of(g, side, mo):
    """(american, no-vig %) for side at the EARLY price: the paid morning look (15:00Z game day, 2020-22) or ESPN's
    open (2023-26)."""
    m = lib.morning_side(mo, g["id"], side)
    if m:
        return m[0], m[2], "morning"
    if g.get("oh") and g.get("oa"):
        p = lib.nv(g["oh"], g["oa"])
        return (g["oh"], p, "open") if side == "home" else (g["oa"], 1 - p, "open")
    return None


def top_men(lg="nba"):
    """{(gid, team): (the top-3 minutes men who PLAYED the team's last game, how many of them sat tonight)}."""
    rows = lib.box_rows(lg)
    mins = defaultdict(lambda: defaultdict(list))
    lastp = {}
    out = {}
    for g in st.full(lg):
        bx = rows.get(g["id"])
        for t in (g["home"], g["away"]):
            k = (g["season"], t)
            mm = mins[k]
            played = {}
            for r in (bx or {}).get(str(t), []):
                try:
                    m = float(r["st"].get("minutes") or 0)
                except (TypeError, ValueError):
                    m = 0.0
                if m > 0:
                    played[r["pid"]] = m
            ng = max((len(v) for v in mm.values()), default=0)
            if bx and ng >= 8 and k in lastp:
                reg = sorted((p for p in mm if len(mm[p]) >= 0.5 * ng and p in lastp[k]), key=lambda p: -sum(mm[p]) / len(mm[p]))[:3]
                if len(reg) == 3:
                    out[(g["id"], t)] = (reg, sum(1 for p in reg if p not in played))
            if played:
                for p, m in played.items():
                    mm[p].append(m)
                lastp[k] = set(played)
    return out


def s1():
    O = h.Out("s1_nba_the_second_night_at_the_morning_price", (2020, 2022), [2023, 2024, 2025, 2026])
    mo = lib.nba_morning()
    pv = st.prevs("nba")
    tm = top_men()
    C = defaultdict(list)
    for g in st.priced("nba"):
        pc = lib.nv(g["mlh"], g["mla"])
        for side, me, th in sides(g):
            e = early_of(g, side, mo)
            if not e:
                continue
            eo, ep, src = e
            p1, p2 = pv.get((g["id"], me)), pv.get((g["id"], th))
            b1 = bool(p1 and hours(p1, g) <= B2B)
            b2 = bool(p2 and hours(p2, g) <= B2B)
            won = (g["hs"] > g["as"]) == (side == "home")
            co = g["mlh"] if side == "home" else g["mla"]
            cp = pc if side == "home" else 1 - pc
            row = dict(s=g["season"], eo=eo, ep=ep, co=co, cp=cp, won=won, src=src)
            state = "second night, they rested" if b1 and not b2 else "both on the second night" if b1 and b2 else \
                "rested, they are on the second night" if b2 else "neither"
            names = ["EVERY side", state]
            if b1:
                names.append("SECOND NIGHT (whoever they play)")
                names.append("SECOND NIGHT (whoever they play) - " + ("on the road" if side == "away" else "at home"))
            if b1 and not b2:
                names.append("second night, they rested - " + ("on the road" if side == "away" else "at home"))
                if p1 and p1["home"] != me:
                    names.append("second night, they rested - both nights on the road")
            t = tm.get((g["id"], me))
            if t is not None:
                names.append(("second night" if b1 else "not a second night") + " | boxed")
                names.append(("second night" if b1 else "not a second night") + (" | a top-3 minutes man SAT" if t[1] else " | all three played"))
                if t[1] >= 2:
                    names.append(("second night" if b1 else "not a second night") + " | 2+ of the top 3 SAT")
            for nm in names:
                C[nm].append(row)
    for lo, hi, word in ((100, 350, "DOG +100..+350 at the EARLY price"), (-150, -101, "SMALL FAVORITE -150..-101 at the EARLY price")):
        O.p(f"\n== {word} (2020-22 the paid 8 AM look / 2023-26 ESPN's open) - bet at the early price vs the same side at the close")
        for nm in sorted(C):
            rs = [r for r in C[nm] if lo <= r["eo"] <= hi]
            if len(rs) < 25:
                continue
            n = len(rs)
            w = sum(r["won"] for r in rs)
            ex = sum(r["ep"] for r in rs)
            var = sum(r["ep"] * (1 - r["ep"]) for r in rs)
            er = sum(lib.profit(r["won"], lib.dec(r["eo"])) for r in rs) / n
            cr = sum(lib.profit(r["won"], lib.dec(r["co"])) for r in rs) / n
            mv = sum(r["cp"] - r["ep"] for r in rs) / n * 100
            worse = sum(1 for r in rs if r["cp"] < r["ep"] - 0.02) / n * 100
            sdm = (sum((r["cp"] - r["ep"] - mv / 100) ** 2 for r in rs) / n) ** 0.5
            mvt = (mv / 100) / (sdm / math.sqrt(n)) if sdm else 0.0
            hv = lambda a: [lib.profit(r["won"], lib.dec(r["eo"])) for r in rs if r["src"] == a]   # noqa: E731
            a, b = hv("morning"), hv("open")
            O.p(f"{nm[:62]:62s} n {n:5d} won {w:4d} vs {ex:6.1f} (z {(w - ex) / math.sqrt(var):+.2f}) early {er * 100:+6.1f}% close {cr * 100:+6.1f}%"
                f" | the close moved {mv:+.2f} pts (t {mvt:+.1f}), 2+ pts against us {worse:.0f}% | 8 AM 20-22 {sum(a) / max(1, len(a)) * 100:+.1f}%/{len(a)}"
                f" open 23-26 {sum(b) / max(1, len(b)) * 100:+.1f}%/{len(b)}")
            seas = " ".join(f"{s % 100}:{sum(lib.profit(r['won'], lib.dec(r['eo'])) for r in rs if r['s'] == s) / max(1, sum(1 for r in rs if r['s'] == s)) * 100:+.0f}/{sum(1 for r in rs if r['s'] == s)}"
                            for s in sorted({r["s"] for r in rs}))
            O.p(f"      seasons {seas}")
        # price-matched placebo for the cell against every side at the early price
        for nm in ("second night, they rested", "second night, they rested - on the road", "SECOND NIGHT (whoever they play)"):
            rs = [r for r in C[nm] if lo <= r["eo"] <= hi]
            bins = defaultdict(list)
            for r in C["EVERY side"]:
                if lo <= r["eo"] <= hi:
                    bins[int(r["eo"] // 25)].append(lib.profit(r["won"], lib.dec(r["eo"])))
            if not rs:
                continue
            got = sum(lib.profit(r["won"], lib.dec(r["eo"])) for r in rs) / len(rs)
            need = defaultdict(int)
            for r in rs:
                need[int(r["eo"] // 25)] += 1
            rnd, hit = random.Random(11), 0
            for _ in range(2000):
                hit += sum(sum(rnd.sample(bins[b_], min(k, len(bins[b_])))) for b_, k in need.items()) / len(rs) <= got
            O.p(f"   price-matched placebo, {nm}: {hit} of 2000 random same-price sets did as badly")
    O.p("\n== how often a top-3 minutes man who played the last game sits")
    for nm in ("second night | boxed", "not a second night | boxed"):
        rs = C[nm]
        k = nm.split(" | ")[0]
        s1_ = len(C[k + " | a top-3 minutes man SAT"])
        s2_ = len(C[k + " | 2+ of the top 3 SAT"])
        O.p(f"{k:22s} team-games {len(rs):5d}: one or more sat {s1_ / max(1, len(rs)) * 100:.1f}%, two or more {s2_ / max(1, len(rs)) * 100:.1f}%")
    O.save()


# ------------------------------------------------------------------ S2 / S3 the altitude hangover
def s2():
    for lg in ("nba", "nhl"):
        pv = st.prevs(lg)
        el = {g["id"]: g for g in st.full(lg)}

        def flags(g, side, me, th, pv=pv, el=el, lg=lg):
            mine = g["hn"] if side == "home" else g["an"]
            if mine in HIGH[lg] or (el[g["id"]]["elev"] or 0) >= 1000:
                return ()

            def hang(t):
                p = pv.get((g["id"], t))
                return p if p and p["hn"] in HIGH[lg] and p["home"] != t and hours(p, g) <= 80 else None
            a, b = hang(me), hang(th)
            out = []
            if a and not b:
                out.append("first game after a road game at altitude (inside 3 days)")
                out.append("... the night after (a back-to-back)" if hours(a, g) <= B2B else "... with a day or two between")
                out.append("... back home" if side == "home" else "... still on the road")
            if b and not a and (g["an"] if side == "home" else g["hn"]) not in HIGH[lg]:
                out.append("ACROSS: facing a team just down from altitude")
            return out

        def tot(g, pv=pv, lg=lg):
            for t in (g["home"], g["away"]):
                p = pv.get((g["id"], t))
                if p and p["hn"] in HIGH[lg] and p["home"] != t and hours(p, g) <= 80 and g["hn"] not in HIGH[lg]:
                    return ["a team just down from altitude"]
        run_rows(f"s2_{lg}_the_altitude_hangover", lg, flags, tot=tot)


def s3():
    d1set = st.d1()
    pv = st.prevs("ncaab")
    el = {g["id"]: g for g in st.full("ncaab")}
    hh = st.home_height("ncaab")

    def flags(g, side, me, th):
        if (el[g["id"]]["elev"] or 0) >= 1000:
            return ()

        def hang(t):
            if (hh.get((g["season"], t)) or 0) >= 1000:
                return None
            p = pv.get((g["id"], t))
            return p if p and not p["neutral"] and p["home"] != t and (p["elev"] or 0) >= 1400 and hours(p, g) <= 104 else None
        a, b = hang(me), hang(th)
        out = []
        if a and not b:
            out.append("first game after a road game 4,600 ft+ up (inside 4 days)")
            out.append("... inside 2 days" if hours(a, g) <= 56 else "... 3-4 days later")
            out.append("... back home" if side == "home" and not g["neutral"] else "... still away")
        if b and not a:
            out.append("ACROSS: facing a team just down from 4,600 ft+")
        return out

    def tot(g):
        for t in (g["home"], g["away"]):
            p = pv.get((g["id"], t))
            if p and not p["neutral"] and p["home"] != t and (p["elev"] or 0) >= 1400 and hours(p, g) <= 104 \
                    and (el[g["id"]]["elev"] or 0) < 1000 and (hh.get((g["season"], t)) or 0) < 1000:
                return ["a team just down from 4,600 ft+"]
    run_rows("s3_ncaab_the_altitude_hangover", "ncaab", flags, d1set=d1set, tot=tot)


# ------------------------------------------------------------------ S4 / S5 / S10 what the last opponent took out of you
def _split(st_, key):
    try:
        a, b = str(st_.get(key) or "").split("-")
        return float(a), float(b)
    except ValueError:
        return None


def style_ranks(lg, feat, minn):
    """{(gid, team): league pct of the team's own season-to-date value BEFORE that game} from ESPN's team box."""
    tb = core.teambox(lg)

    def counters(g, t, o):
        b = (tb.get(g["id"]) or {})
        me, th = b.get(str(t)), b.get(str(o))
        if not me or not th:
            return None
        return feat(me, th)
    rk = core.ranked(st.full(lg), counters, lambda s, n: {"v": s["v"] / max(1.0, s["n"])} if s.get("n") else None, minn,
                     minteams=20 if lg != "ncaab" else 150)
    return {k: v["v"][1] for k, v in rk.items()}


def hangover(tag, lg, feat, minn, word, max_h, d1set=None, total=True):
    rk = style_ranks(lg, feat, minn)
    pv = st.prevs(lg)

    def hot(g, t):
        p = pv.get((g["id"], t))
        if not p or hours(p, g) > max_h:
            return None
        o = p["away"] if p["home"] == t else p["home"]
        r = rk.get((p["id"], o))
        return (p, r) if r is not None else None

    def flags(g, side, me, th):
        a, b = hot(g, me), hot(g, th)
        if not a or not b:
            return ()
        out = ["BOXED both last opponents ranked"]
        if a[1] >= 0.8 and b[1] < 0.8:
            out.append(f"the game after facing a top-fifth {word} team")
            out.append("... on a back-to-back" if hours(a[0], g) <= B2B else "... with a day or more between")
            out.append("... at home" if side == "home" else "... on the road")
        if b[1] >= 0.8 and a[1] < 0.8:
            out.append(f"ACROSS: facing a team just off a top-fifth {word} team")
        if a[1] <= 0.2 and b[1] > 0.2:
            out.append(f"CONTROL: the game after facing a bottom-fifth {word} team")
        return out

    def tot(g):
        a, b = hot(g, g["home"]), hot(g, g["away"])
        if not a or not b:
            return ()
        out = ["BOXED"]
        if a[1] >= 0.8 or b[1] >= 0.8:
            out.append(f"a team just off a top-fifth {word} team")
        if a[1] >= 0.8 and b[1] >= 0.8:
            out.append(f"BOTH just off a top-fifth {word} team")
        return out
    sf.LT, sf.LH = BT, BH                                  # (the box seasons: train 2021-23 / held 2024-26)
    try:
        run_rows(tag, lg, flags, d1set=d1set, tot=tot if total else None, train=BT, held=BH)
    finally:
        sf.LT, sf.LH = LT, LH


def pace_feat(me, th):
    out = []
    for b in (me, th):
        fg, ft = _split(b, "fieldGoalsMade-fieldGoalsAttempted"), _split(b, "freeThrowsMade-freeThrowsAttempted")
        try:
            orb = float(b.get("offensiveRebounds") or 0)
            to = float(b.get("totalTurnovers") or b.get("turnovers") or 0)
        except (TypeError, ValueError):
            return None
        if not fg or not ft:
            return None
        out.append(fg[1] - orb + to + 0.44 * ft[1])
    return {"v": (out[0] + out[1]) / 2.0, "n": 1.0}


def hits_feat(me, th):
    try:
        return {"v": float(me.get("hits")), "n": 1.0}
    except (TypeError, ValueError):
        return None


def s4():
    hangover("s4_nba_the_pace_hangover", "nba", pace_feat, 10, "pace", 54)


def s5():
    hangover("s5_nhl_the_hit_hangover", "nhl", hits_feat, 10, "hitting", 54)


def s10():
    hangover("s10_ncaab_the_pace_hangover", "ncaab", pace_feat, 5, "tempo", 80, d1set=st.d1())


# ------------------------------------------------------------------ S6-S9 the last game before time off
def before_break(tag, lg, gap_h, word, d1set=None, min_games=0, last_date="04-05"):
    nx = nexts(lg)
    cnt = defaultdict(int)
    seen_ = {}
    for g in st.full(lg):
        for t in (g["home"], g["away"]):
            seen_[(g["id"], t)] = cnt[(g["season"], t)]
            cnt[(g["season"], t)] += 1

    def off(g, t):
        n = nx.get((g["id"], t))
        if not n or n["stype"] != "2" or seen_.get((g["id"], t), 0) < min_games:
            return None                                   # (the last game of the season is not "before a break")
        return hours(g, n) >= gap_h

    def flags(g, side, me, th):
        a, b = off(g, me), off(g, th)
        if a is None or b is None:
            return ()
        out = ["BOTH have a next game"]
        if a and not b:
            out.append(f"the last game before {word} (they play on)")
            out.append("... at home" if side == "home" else "... on the road")
        if b and not a:
            out.append(f"ACROSS: they have {word} coming, we play on")
        if a and b:
            out.append(f"BOTH go into {word}")
        return out

    def tot(g):
        a, b = off(g, g["home"]), off(g, g["away"])
        if a and b:
            return [f"both go into {word}"]
        if a or b:
            return [f"one side goes into {word}"]
    run_rows(tag, lg, flags, d1set=d1set, pool="BOTH have a next game", tot=tot)


def s6():
    before_break("s6_nba_the_last_game_before_time_off", "nba", 96, "3+ days off")


def s7():
    before_break("s7_nhl_the_last_game_before_time_off", "nhl", 96, "3+ days off")


def s8():
    before_break("s8_nfl_the_game_before_the_bye", "nfl", 12 * 24, "its bye")


def s9():
    before_break("s9_ncaab_the_last_game_before_a_week_off", "ncaab", 7 * 24 - 4, "7+ days off", d1set=st.d1(), min_games=3)


def s1b():
    """S1's control at the CLOSE on every season on file (2018-26): is the second-night dog a loser at the closing price too?"""
    pv = st.prevs("nba")

    def flags(g, side, me, th):
        p1, p2 = pv.get((g["id"], me)), pv.get((g["id"], th))
        b1, b2 = bool(p1 and hours(p1, g) <= B2B), bool(p2 and hours(p2, g) <= B2B)
        if b1 and not b2:
            return ["second night, they rested", "second night, they rested - " + ("at home" if side == "home" else "on the road")]
        if b2 and not b1:
            return ["rested, they are on the second night"]
        if b1 and b2:
            return ["both on the second night"]
    run_rows("s1b_nba_the_second_night_at_the_close", "nba", flags)


if __name__ == "__main__":
    for w in sys.argv[1:] or [f"s{i}" for i in range(1, 11)]:
        print(f"\n######## {w}")
        globals()[w]()
