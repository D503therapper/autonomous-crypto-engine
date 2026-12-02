"""12/2 daily studies - ten NEW reads (each checked against SPORTS_FINDINGS.md with seen.py first). Every cell is fixed
before the run; nothing from after the game; regular season; ESPN's close at its own juice unless it says EARLY.

  s1   NBA      EARLY price: the dog whose OWN top-3 minutes man sat its LAST game (known at 8 AM) - does he come back,
                and which way does the close go
  s2   NBA      EARLY price: the dog FACING a team whose top-3 minutes man sat its last game
  s3   NBA      EARLY price: the dog on its 3rd game in 4 nights / 4th in 6 that is NOT a second night (rest days are
                picked in the thick of the schedule too) - itself and the side across
  s4   NBA/NHL  THE PRICE FLIPPED SINCE THE LAST MEETING: tonight's dog was the favorite the last time these two met
                this season (the same building / either building)
  s5   NBA/CBB  THE BOOK'S BIGGEST / SMALLEST TOTAL OF A TEAM'S SEASON (the number, not the score)
  s6   NHL      THE FIRST GAME BACK FROM THE CHRISTMAS BREAK (and the last one before it)
  s7   NFL      FROM A TEAM'S 12TH GAME: both teams .400 or worse / both .600 or better - the dog and the total
  s8   NHL      EARLY price: the dog whose OWN top ice-time skater / top scorer sat its LAST game (S1's hockey twin)
  x8   CBB      (run, then CAUGHT: it is the built 11/5 weight's ground - not counted) the first game back from an
                island / overseas tournament
  s9   NHL      THE RECORD PAST REGULATION (overtime and the shootout - 3-on-3 and a skills contest)
  s10  NBA/NHL  THE LONGEST / SHORTEST PRICE OF A TEAM'S SEASON
python results/studies/daily_1202/s_today.py [s1 ... s10]"""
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
import y  # noqa: E402  (the 12/1 machinery: run_rows, nexts, hours, early_of, sides)
import sports_data as sd  # noqa: E402

B2B = 29.0
hours, sides = y.hours, y.sides


# ------------------------------------------------------------------ the EARLY-price printer (the 12/1 S1 printer, shared)
def early_print(O, C, bands, placebo=(), pool="EVERY side"):
    for lo, hi, word in bands:
        O.p(f"\n== {word} (the paid 8 AM look where we hold it / ESPN's open 2023-26) - bet at the early price vs the same side at the close")
        for nm in sorted(C):
            rs = [r for r in C[nm] if lo <= r["eo"] <= hi]
            if len(rs) < 25:
                continue
            n = len(rs)
            w = sum(r["won"] for r in rs)
            ex = sum(r["ep"] for r in rs)
            var = sum(r["ep"] * (1 - r["ep"]) for r in rs)
            pe = lambda r: lib.profit(r["won"], lib.dec(r["eo"]))   # noqa: E731
            er = sum(pe(r) for r in rs) / n
            cr = sum(lib.profit(r["won"], lib.dec(r["co"])) for r in rs) / n
            mv = sum(r["cp"] - r["ep"] for r in rs) / n * 100
            sdm = (sum((r["cp"] - r["ep"] - mv / 100) ** 2 for r in rs) / n) ** 0.5
            mvt = (mv / 100) / (sdm / math.sqrt(n)) if sdm else 0.0
            a, b = [pe(r) for r in rs if r["src"] == "morning"], [pe(r) for r in rs if r["src"] == "open"]
            O.p(f"{nm[:70]:70s} n {n:5d} won {w:4d} vs {ex:6.1f} (z {(w - ex) / math.sqrt(var):+.2f}) early {er * 100:+6.1f}% close {cr * 100:+6.1f}%"
                f" | the close moved {mv:+.2f} pts (t {mvt:+.1f}) | 8 AM {sum(a) / max(1, len(a)) * 100:+.1f}%/{len(a)}"
                f" open {sum(b) / max(1, len(b)) * 100:+.1f}%/{len(b)}")
            seas = " ".join(f"{s % 100}:{sum(pe(r) for r in rs if r['s'] == s) / max(1, sum(1 for r in rs if r['s'] == s)) * 100:+.0f}/{sum(1 for r in rs if r['s'] == s)}"
                            for s in sorted({r["s"] for r in rs}))
            O.p(f"      seasons {seas}")
        bins = defaultdict(list)
        for r in C[pool]:
            if lo <= r["eo"] <= hi:
                bins[int(r["eo"] // 25)].append(lib.profit(r["won"], lib.dec(r["eo"])))
        for nm, fade in placebo:
            rs = [r for r in C[nm] if lo <= r["eo"] <= hi]
            if len(rs) < 40:
                continue
            got = sum(lib.profit(r["won"], lib.dec(r["eo"])) for r in rs) / len(rs)
            need = defaultdict(int)
            for r in rs:
                need[int(r["eo"] // 25)] += 1
            rnd, hit = random.Random(11), 0
            for _ in range(2000):
                v = sum(sum(rnd.sample(bins[b_], min(k, len(bins[b_])))) for b_, k in need.items()) / len(rs)
                hit += (v <= got) if fade else (v >= got)
            O.p(f"   price-matched placebo, {nm}: {hit} of 2000 random same-price sets did as {'badly' if fade else 'well'}")


def early_rows(lg="nba"):
    """every priced side with its early price: [(g, side, me, th, row)]"""
    mo = lib.nba_morning() if lg == "nba" else lib.nhl_morning()
    out = []
    for g in st.priced(lg):
        pc = lib.nv(g["mlh"], g["mla"])
        for side, me, th in sides(g):
            e = y.early_of(g, side, mo)
            if not e:
                continue
            eo, ep, src = e
            won = (g["hs"] > g["as"]) == (side == "home")
            out.append((g, side, me, th, dict(s=g["season"], eo=eo, ep=ep, co=g["mlh"] if side == "home" else g["mla"],
                                              cp=pc if side == "home" else 1 - pc, won=won, src=src)))
    return out


BANDS_E = ((100, 350, "DOG +100..+350 at the EARLY price"), (-150, -101, "SMALL FAVORITE -150..-101 at the EARLY price"))


# ------------------------------------------------------------------ S1 / S2 a top-3 minutes man sat the LAST game
def men_state(lg="nba"):
    """{(gid, team): (sat_last, new_abs, long_abs, back, sat_tonight)} over the team's three top-minutes men of the
    season to date (8+ team games, each in half of them or more): how many sat the LAST game, how many of those had
    played the game before it (a NEW absence) / had missed 2+ straight, how many of the men who sat the last game play
    TONIGHT (known only after the board), how many of the three sit tonight."""
    rows = lib.box_rows(lg)
    mins = defaultdict(lambda: defaultdict(list))
    hist = defaultdict(list)                      # (season, team) -> [set of men who played], oldest first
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
            ng = len(hist[k])
            if bx and played and ng >= 8:
                reg = sorted((p for p in mm if len(mm[p]) >= 0.5 * ng), key=lambda p: -sum(mm[p]) / len(mm[p]))[:3]
                if len(reg) == 3:
                    last, prev = hist[k][-1], hist[k][-2]
                    sat = [p for p in reg if p not in last]
                    out[(g["id"], t)] = (len(sat), sum(1 for p in sat if p in prev), sum(1 for p in sat if p not in prev),
                                         sum(1 for p in sat if p in played), sum(1 for p in reg if p not in played))
            if played:
                for p, m in played.items():
                    mm[p].append(m)
                hist[k].append(set(played))
    return out


def s1s2():
    ms = men_state()
    pv = st.prevs("nba")
    for tag, own in (("s1_nba_early_own_top3_man_sat_the_last_game", True), ("s2_nba_early_facing_a_team_whose_top3_man_sat_its_last_game", False)):
        O = h.Out(tag, (2020, 2022), [2023, 2024, 2025, 2026])
        C = defaultdict(list)
        for g, side, me, th, row in early_rows():
            a, b = ms.get((g["id"], me)), ms.get((g["id"], th))
            if a is None or b is None:
                continue
            C["EVERY side"].append(row)
            x, o = (a, b) if own else (b, a)
            who = "OWN" if own else "THEIR"
            if x[0] == 0 and o[0] == 0:
                C["nobody sat either team's last game"].append(row)
            if x[0] >= 1:
                C[f"{who} top-3 minutes man sat the last game"].append(row)
                C[f"{who} man sat the last game | {'the other team whole' if o[0] == 0 else 'the other team short too'}"].append(row)
                if x[0] >= 2:
                    C[f"{who} 2+ of the top 3 sat the last game"].append(row)
                if x[1] >= 1 and x[2] == 0:
                    C[f"{who} man sat the last game | a NEW absence (he played the game before)"].append(row)
                if x[2] >= 1:
                    C[f"{who} man sat the last game | he has missed 2+ straight"].append(row)
                C[f"{who} man sat the last game | (after the board) {'a man is BACK tonight' if x[3] >= 1 else 'nobody back tonight'}"].append(row)
                p = pv.get((g["id"], me if own else th))
                if p and hours(p, g) <= B2B:
                    C[f"{who} man sat the last game | that team on its second night"].append(row)
        early_print(O, C, BANDS_E, placebo=((f"{'OWN' if own else 'THEIR'} top-3 minutes man sat the last game", own),
                                             (f"{'OWN' if own else 'THEIR'} man sat the last game | a NEW absence (he played the game before)", own),
                                             (f"{'OWN' if own else 'THEIR'} man sat the last game | he has missed 2+ straight", own)))
        O.p("\n== how often the man who sat the last game is back")
        for nm in sorted(C):
            if "(after the board)" in nm:
                O.p(f"{nm}: {len(C[nm])} sides (any price)")
        O.save()


# ------------------------------------------------------------------ S3 the thick of the schedule, not a second night
def dense(lg="nba"):
    """{(gid, team): (games in the 78 hours before this tip, games in the 126 hours before, hours since the last)}"""
    seen, out = defaultdict(list), {}
    for g in st.full(lg):
        t0 = st.ts(g["start"])
        for t in (g["home"], g["away"]):
            prev = seen[(g["season"], t)]
            if prev:
                out[(g["id"], t)] = (sum(1 for x in prev if t0 - x <= 78 * 3600), sum(1 for x in prev if t0 - x <= 126 * 3600),
                                     (t0 - prev[-1]) / 3600.0)
            prev.append(t0)
    return out


def s3():
    O = h.Out("s3_nba_early_the_thick_of_the_schedule_not_a_second_night", (2020, 2022), [2023, 2024, 2025, 2026])
    dn = dense()
    C = defaultdict(list)
    for g, side, me, th, row in early_rows():
        a, b = dn.get((g["id"], me)), dn.get((g["id"], th))
        if a is None or b is None:
            continue
        C["EVERY side"].append(row)
        thick = lambda x: x[2] > B2B and (x[0] >= 2 or x[1] >= 3)   # noqa: E731
        if a[2] > B2B and b[2] > B2B:
            C["neither on a second night"].append(row)
        if thick(a):
            C["3RD IN 4 NIGHTS / 4TH IN 6, NOT A SECOND NIGHT"].append(row)
            C["... " + ("3rd game in 4 nights" if a[0] >= 2 else "4th in 6 only")].append(row)
            C["... " + ("on the road" if side == "away" else "at home")].append(row)
            C["... " + ("they are in the thick of it too / on a second night" if (thick(b) or b[2] <= B2B) else "they are fresh")].append(row)
        if thick(b) and not thick(a) and a[2] > B2B:
            C["ACROSS: fresh, facing a team on its 3rd in 4 / 4th in 6 (not a second night)"].append(row)
    early_print(O, C, BANDS_E, placebo=(("3RD IN 4 NIGHTS / 4TH IN 6, NOT A SECOND NIGHT", True),
                                         ("ACROSS: fresh, facing a team on its 3rd in 4 / 4th in 6 (not a second night)", False)))
    O.save()


# ------------------------------------------------------------------ S4 the price flipped since the last meeting
def s4():
    for lg in ("nba", "nhl"):
        last = {}
        seenp = {}
        for g in st.priced(lg):
            k = (g["season"], frozenset((g["home"], g["away"])))
            if k in last:
                seenp[g["id"]] = last[k]
            last[k] = g

        def flags(g, side, me, th, seenp=seenp):
            p = seenp.get(g["id"])
            if not p:
                return ()
            mine_then = p["mlh"] if p["home"] == me else p["mla"]
            mine_now = g["mlh"] if side == "home" else g["mla"]
            same = p["home"] == g["home"]
            won_then = (p["hs"] > p["as"]) == (p["home"] == me)
            out = ["met before this season"]
            if mine_then < 0 < mine_now or (mine_then <= -110 and mine_now >= 100):
                out.append("WAS THE FAVORITE THE LAST MEETING, the dog tonight")
                out.append("... the same building" if same else "... the other building")
                out.append("... and won that one" if won_then else "... and lost that one")
            elif mine_now < 0 < mine_then:
                out.append("WAS THE DOG THE LAST MEETING, the favorite tonight")
                out.append("flip to favorite ... the same building" if same else "flip to favorite ... the other building")
                out.append("flip to favorite ... and won that one" if won_then else "flip to favorite ... and lost that one")
            return out
        y.run_rows(f"s4_{lg}_the_price_flipped_since_the_last_meeting", lg, flags,
                   bands=((100, 350, "dog +100..+350"), (-150, -101, "small fav -150..-101"), (-400, -151, "favorite -151..-400")))


# ------------------------------------------------------------------ S5 the book's biggest / smallest total of a team's season
def s5():
    for lg, d1set, minn in (("nba", None, 10), ("ncaab", st.d1(), 6)):
        tots = defaultdict(list)
        state = {}
        for g in st.priced(lg, d1set):
            if g["total"] is None:
                continue
            for t in (g["home"], g["away"]):
                prev = tots[(g["season"], t)]
                if len(prev) >= minn:
                    state[(g["id"], t)] = "high" if g["total"] > max(prev) else "low" if g["total"] < min(prev) else "mid"
                prev.append(g["total"])

        def flags(g, side, me, th, state=state):
            a, b = state.get((g["id"], me)), state.get((g["id"], th))
            if a is None or b is None:
                return ()
            out = ["both teams 'games in'"]
            if a == "high":
                out.append("THE BIGGEST TOTAL OF ITS SEASON")
                out.append("... and of theirs too" if b == "high" else "... not theirs")
            if a == "low":
                out.append("THE SMALLEST TOTAL OF ITS SEASON")
                out.append("smallest ... and of theirs too" if b == "low" else "smallest ... not theirs")
            return out

        def tot(g, state=state):
            a, b = state.get((g["id"], g["home"])), state.get((g["id"], g["away"]))
            if a is None or b is None:
                return ()
            out = ["both 'games in' (the control)"]
            for w, word in (("high", "BIGGEST"), ("low", "SMALLEST")):
                if a == w and b == w:
                    out.append(f"the {word} total of BOTH teams' seasons")
                elif a == w or b == w:
                    out.append(f"the {word} total of ONE team's season")
                    out.append(f"the {word} total of the {'HOME' if a == w else 'ROAD'} team's season only")
            return out
        y.run_rows(f"s5_{lg}_the_books_biggest_and_smallest_total_of_a_teams_season", lg, flags, d1set=d1set, tot=tot)


# ------------------------------------------------------------------ S6 the Christmas break
def s6():
    pv = st.prevs("nhl")
    nx = y.nexts("nhl")

    def state(g, t):
        md = g["start"][5:10]
        p, n = pv.get((g["id"], t)), nx.get((g["id"], t))
        if "12-26" <= md <= "12-29" and p and hours(p, g) >= 72 and p["start"][5:10] <= "12-25":
            return "back"
        if "12-21" <= md <= "12-24" and n and hours(g, n) >= 72 and n["start"][5:10] >= "12-26":
            return "last"
        return None

    def flags(g, side, me, th):
        a, b = state(g, me), state(g, th)
        out = []
        if a == "back":
            out.append("FIRST GAME BACK FROM THE CHRISTMAS BREAK")
            out.append("back ... at home" if side == "home" else "back ... on the road")
            p = pv.get((g["id"], me))
            out.append("back ... off 4+ days" if p and hours(p, g) >= 96 else "back ... off exactly 3 days")
        if a == "last":
            out.append("LAST GAME BEFORE THE CHRISTMAS BREAK")
            out.append("last ... at home" if side == "home" else "last ... on the road")
        return out

    def tot(g):
        a = state(g, g["home"]) or state(g, g["away"])
        return [{"back": "the first game back from the Christmas break", "last": "the last game before the Christmas break"}[a]] if a else ()
    y.run_rows("s6_nhl_the_christmas_break", "nhl", flags, tot=tot,
               bands=((100, 350, "dog +100..+350"), (-150, -101, "small fav -150..-101"), (-400, -151, "favorite -151..-400")))


# ------------------------------------------------------------------ S7 the NFL game nobody needs / everybody needs
def s7():
    rec = defaultdict(lambda: [0, 0])
    stt = {}
    for g in st.full("nfl"):
        if g["stype"] != "2":
            continue
        for t in (g["home"], g["away"]):
            w, lo = rec[(g["season"], t)]
            if w + lo >= 11:
                stt[(g["id"], t)] = w / (w + lo)
        if g["hs"] != g["as"]:
            hw = g["hs"] > g["as"]
            rec[(g["season"], g["home"])][0 if hw else 1] += 1
            rec[(g["season"], g["away"])][1 if hw else 0] += 1

    def kind(g):
        a, b = stt.get((g["id"], g["home"])), stt.get((g["id"], g["away"]))
        if a is None or b is None:
            return None
        if a <= 0.4 and b <= 0.4:
            return "BOTH .400 OR WORSE"
        if a >= 0.6 and b >= 0.6:
            return "BOTH .600 OR BETTER"
        if (a <= 0.4) != (b <= 0.4) and (a >= 0.6 or b >= 0.6):
            return "one .600+, one .400 or worse (the control)"
        return "the rest from game 12 on"

    def flags(g, side, me, th):
        k = kind(g)
        if not k:
            return ()
        out = ["from each team's 12th game", k]
        if k.startswith("BOTH"):
            out.append(k + (" - at home" if side == "home" else " - on the road"))
        return out

    def tot(g):
        k = kind(g)
        return ["from each team's 12th game (the control)", k] if k else ()
    y.run_rows("s7_nfl_both_bad_both_good_from_game_12", "nfl", flags, tot=tot,
               bands=((100, 350, "dog +100..+350"), (-150, -101, "small fav -150..-101"), (-400, -151, "favorite -151..-400")))


# ------------------------------------------------------------------ S8 back from the islands
ISLAND = {"Nassau", "Freeport", "Bimini", "George Town", "Montego Bay", "Saint Thomas", "Charlotte Amalie", "San Juan",
          "Bayamon", "Maui", "Lahaina", "Honolulu", "Laie", "Cancun", "Anchorage", "Fairbanks", "Dublin", "Belfast",
          "London", "Paris", "Rome", "Shanghai", "Tokyo", "Ramstein", "Abu Dhabi", "Santo Domingo", "Vancouver",
          "Victoria", "Playa del Carmen", "Puerto Vallarta", "Kingston", "Lihue", "Kailua-Kona", "Hilo"}


def nhl_state():
    """{(gid, team): (top3 sat last, top scorer sat last, any of them back tonight)} - the three skaters with the most
    ice time a game this season to date and the leader in points a game (10+ team games, each in half or more)."""
    rows = lib.box_rows("nhl")
    toi, pts = defaultdict(lambda: defaultdict(list)), defaultdict(lambda: defaultdict(list))
    hist = defaultdict(list)
    out = {}
    for g in st.full("nhl"):
        bx = rows.get(g["id"])
        for t in (g["home"], g["away"]):
            k = (g["season"], t)
            played = {}
            for r in (bx or {}).get(str(t), []):
                if r.get("group") in ("goalies", "goalie") or r.get("pos") == "G":
                    continue
                m = lib.toi(r["st"].get("timeOnIce")) or 0.0
                if m > 0:
                    played[r["pid"]] = (m, lib.num(r["st"].get("goals")) or 0.0, lib.num(r["st"].get("assists")) or 0.0)
            ng = len(hist[k])
            if bx and played and ng >= 10:
                ok = [p for p in toi[k] if len(toi[k][p]) >= 0.5 * ng]
                reg = sorted(ok, key=lambda p: -sum(toi[k][p]) / len(toi[k][p]))[:3]
                top = max(ok, key=lambda p: sum(pts[k][p]) / len(pts[k][p]), default=None)
                if len(reg) == 3 and top:
                    last = hist[k][-1]
                    sat = [p for p in reg if p not in last]
                    out[(g["id"], t)] = (len(sat), top not in last, any(p in played for p in sat) or (top not in last and top in played))
            if played:
                for p, (m, go, a) in played.items():
                    toi[k][p].append(m)
                    pts[k][p].append(go + a)
                hist[k].append(set(played))
    return out


def s8():
    O = h.Out("s8_nhl_early_own_top_skater_sat_the_last_game", (2021, 2023), [2024, 2025, 2026])
    ns = nhl_state()
    pv = st.prevs("nhl")
    C = defaultdict(list)
    for g, side, me, th, row in early_rows("nhl"):
        a, b = ns.get((g["id"], me)), ns.get((g["id"], th))
        if a is None or b is None:
            continue
        C["EVERY side"].append(row)
        if a[0] == 0 and not a[1]:
            C["all of OUR top men played the last game"].append(row)
        if a[0] >= 1:
            C["OWN top-3 ice-time skater sat the last game"].append(row)
            C["own top-3 skater sat | " + ("their top men all played" if b[0] == 0 and not b[1] else "they are short too")].append(row)
            p = pv.get((g["id"], me))
            C["own top-3 skater sat | " + ("on a second night" if p and hours(p, g) <= B2B else "not a second night")].append(row)
        if a[1]:
            C["OWN top scorer sat the last game"].append(row)
        if a[0] >= 1 or a[1]:
            C["OWN top-3 skater OR top scorer sat the last game"].append(row)
            C["own top man sat | (after the board) " + ("a man is BACK tonight" if a[2] else "nobody back tonight")].append(row)
        if (b[0] >= 1 or b[1]) and a[0] == 0 and not a[1]:
            C["ACROSS: whole, THEIR top-3 skater or top scorer sat the last game"].append(row)
    early_print(O, C, BANDS_E + ((-400, -151, "FAVORITE -151..-400 at the EARLY price"),),
                placebo=(("OWN top-3 ice-time skater sat the last game", True), ("OWN top scorer sat the last game", True),
                         ("OWN top-3 skater OR top scorer sat the last game", True),
                         ("ACROSS: whole, THEIR top-3 skater or top scorer sat the last game", False)))
    O.save()


def x8():
    d1set = st.d1()
    raw = sd.load_games("ncaab")
    far = {gid for gid, g in raw.items() if g.get("city") in ISLAND and (str(g.get("neutral")) == "1" or (g.get("country") or "USA") not in ("", "USA"))}
    print("games at an island / overseas neutral site:", len(far))
    pv = st.prevs("ncaab")
    cnt = defaultdict(int)

    def back(g, t):
        p = pv.get((g["id"], t))
        return p if p and p["id"] in far and g["id"] not in far and hours(p, g) <= 12 * 24 else None

    def flags(g, side, me, th):
        a, b = back(g, me), back(g, th)
        out = []
        if a and not b:
            cnt["n"] += 1
            out.append("FIRST GAME BACK FROM AN ISLAND / OVERSEAS TOURNAMENT")
            out.append("... at home" if side == "home" and not g["neutral"] else "... away / neutral")
            out.append("... inside 5 days" if hours(a, g) <= 120 else "... 5-12 days later")
            won = (a["hs"] > a["as"]) == (a["home"] == me)
            out.append("... won its last game there" if won else "... lost its last game there")
        if b and not a:
            out.append("ACROSS: facing a team in its first game back")
        if a and b:
            out.append("both just back")
        return out

    def tot(g):
        return ["a team in its first game back from an island tournament"] if back(g, g["home"]) or back(g, g["away"]) else ()
    y.run_rows("x8_ncaab_the_first_game_back_from_an_island_tournament", "ncaab", flags, d1set=d1set, tot=tot,
               bands=((100, 350, "dog +100..+350"), (-150, -101, "small fav -150..-101"), (-400, -151, "favorite -151..-400")))


# ------------------------------------------------------------------ S9 the record past regulation
def s9():
    rec = defaultdict(lambda: [0, 0, 0, 0])       # OT+SO wins, losses, shootout wins, losses
    stt = {}
    for g in st.full("nhl"):
        if g["stype"] != "2":
            continue
        for t in (g["home"], g["away"]):
            stt[(g["id"], t)] = tuple(rec[(g["season"], t)])
        if g["periods"] >= 4 and g["hs"] != g["as"]:
            hw = g["hs"] > g["as"]
            for t, w in ((g["home"], hw), (g["away"], not hw)):
                r = rec[(g["season"], t)]
                r[0 if w else 1] += 1
                if g["periods"] >= 5:
                    r[2 if w else 3] += 1

    def flags(g, side, me, th):
        a, b = stt.get((g["id"], me)), stt.get((g["id"], th))
        if not a or not b:
            return ()
        out = []
        n = a[0] + a[1]
        if n >= 5:
            out.append("5+ games past regulation (the control)")
            if a[0] - a[1] >= 3:
                out.append("LUCKY PAST REGULATION (3+ more wins than losses there)")
                out.append("lucky ... and they are not" if b[0] - b[1] < 3 else "lucky ... both")
            if a[1] - a[0] >= 3:
                out.append("UNLUCKY PAST REGULATION (3+ more losses than wins there)")
                out.append("unlucky ... and they are not" if b[1] - b[0] < 3 else "unlucky ... both")
            if a[1] - a[0] >= 3 and b[0] - b[1] >= 3:
                out.append("UNLUCKY against LUCKY")
            if a[0] - a[1] >= 3 and b[1] - b[0] >= 3:
                out.append("LUCKY against UNLUCKY")
        if a[2] + a[3] >= 3:
            if a[2] - a[3] >= 3:
                out.append("3+ more shootout wins than losses")
            if a[3] - a[2] >= 3:
                out.append("3+ more shootout losses than wins")
        return out
    y.run_rows("s9_nhl_the_record_past_regulation", "nhl", flags,
               bands=((100, 350, "dog +100..+350"), (-150, -101, "small fav -150..-101"), (-400, -151, "favorite -151..-400")))


# ------------------------------------------------------------------ S10 the longest / shortest price of a team's season
def s10():
    for lg, minn in (("nba", 15), ("nhl", 15)):
        ps = defaultdict(list)
        stt = {}
        for g in st.priced(lg):
            p = lib.nv(g["mlh"], g["mla"])
            for t, q in ((g["home"], p), (g["away"], 1 - p)):
                prev = ps[(g["season"], t)]
                if len(prev) >= minn:
                    lo_, hi_ = min(prev), max(prev)
                    stt[(g["id"], t)] = ("long", lo_ - q) if q < lo_ else ("short", q - hi_) if q > hi_ else ("mid", 0.0)
                prev.append(q)

        def flags(g, side, me, th, stt=stt):
            a, b = stt.get((g["id"], me)), stt.get((g["id"], th))
            if a is None or b is None:
                return ()
            out = ["15+ priced games in (the control)"]
            if a[0] == "long":
                out.append("THE LONGEST PRICE OF ITS SEASON")
                out.append("longest ... by 3+ points of win chance" if a[1] >= 0.03 else "longest ... by under 3 points")
                out.append("longest ... at home" if side == "home" else "longest ... on the road")
            if a[0] == "short":
                out.append("THE SHORTEST PRICE OF ITS SEASON")
                out.append("shortest ... by 3+ points of win chance" if a[1] >= 0.03 else "shortest ... by under 3 points")
                out.append("shortest ... at home" if side == "home" else "shortest ... on the road")
            return out
        y.run_rows(f"s10_{lg}_the_longest_and_shortest_price_of_a_teams_season", lg, flags,
                   bands=((100, 350, "dog +100..+350"), (-150, -101, "small fav -150..-101"), (-400, -151, "favorite -151..-400"),
                          (-2000, -401, "favorite past -400")))


RUN = {"s1": s1s2, "s2": s1s2, "s3": s3, "s4": s4, "s5": s5, "s6": s6, "s7": s7, "s8": s8, "x8": x8, "s9": s9, "s10": s10}

if __name__ == "__main__":
    done = set()
    for a in sys.argv[1:] or list(RUN):
        f = RUN[a]
        if f not in done:
            done.add(f)
            f()
