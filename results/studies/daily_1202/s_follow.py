"""12/2 daily studies - the controls on the cells of s_today.py that stood out (each cut fixed before these ran):
  f1   S1  the NBA dog whose own top-3 minutes man sat its last game AT THE CLOSE, 2018-26 (two seasons the early
           sample never saw; train 2018-21 / held 2022-26, every season, ESPN's open, a price-matched placebo), with
           the favorite bands and the side across
  f1b  S1  at the EARLY price: one man / two or more, not on a second night, the favorite bands, season by season
           against the dog pool
  fx8  X8  college hoops, the first game back from an island / overseas tournament against the control (the first
           game back from a MAINLAND neutral-site game), an ATS placebo, by how far the trip was
python results/studies/daily_1202/s_follow.py [f1 f1b fx8]"""
import os
import random
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib  # noqa: E402
import h  # noqa: E402
import st  # noqa: E402
import y  # noqa: E402
import s_today as S  # noqa: E402
import sports_data as sd  # noqa: E402

BANDS = ((100, 350, "dog +100..+350"), (-150, -101, "small fav -150..-101"), (-400, -151, "favorite -151..-400"))


def f1():
    ms = S.men_state()
    pv = st.prevs("nba")

    def flags(g, side, me, th):
        a, b = ms.get((g["id"], me)), ms.get((g["id"], th))
        if a is None or b is None:
            return ()
        out = ["boxed (the control)"]
        if a[0] == 0 and b[0] == 0:
            out.append("nobody sat either team's last game")
        if a[0] >= 1:
            out.append("OWN TOP-3 MINUTES MAN SAT THE LAST GAME")
            out.append("... one man" if a[0] == 1 else "... two or more")
            out.append("... a new absence (he played the game before)" if a[2] == 0 else "... he has missed 2+ straight")
            out.append("... the other team whole" if b[0] == 0 else "... the other team short too")
            p = pv.get((g["id"], me))
            out.append("... on a second night" if p and S.hours(p, g) <= S.B2B else "... not a second night")
            out.append("... at home" if side == "home" else "... on the road")
        if b[0] >= 1 and a[0] == 0:
            out.append("ACROSS: whole, facing a team whose top-3 man sat its last game")
        return out
    y.run_rows("f1_nba_own_top3_man_sat_the_last_game_at_the_close", "nba", flags, bands=BANDS, pool="boxed (the control)")


def f1b():
    O = h.Out("f1b_nba_own_top3_man_sat_early_dose_and_seasons", (2020, 2022), [2023, 2024, 2025, 2026])
    ms = S.men_state()
    pv = st.prevs("nba")
    C = defaultdict(list)
    for g, side, me, th, row in S.early_rows():
        a, b = ms.get((g["id"], me)), ms.get((g["id"], th))
        if a is None or b is None:
            continue
        C["EVERY side"].append(row)
        p = pv.get((g["id"], me))
        b2b = bool(p and S.hours(p, g) <= S.B2B)
        if a[0] == 0:
            C["all three played the last game"].append(row)
            if not b2b:
                C["all three played the last game, not a second night"].append(row)
        if a[0] >= 1:
            C["OWN top-3 minutes man sat the last game"].append(row)
            C["... one man" if a[0] == 1 else "... two or more"].append(row)
            C["... on its second night" if b2b else "... NOT on a second night"].append(row)
            C["... at home" if side == "home" else "... on the road"].append(row)
    S.early_print(O, C, S.BANDS_E + ((-400, -151, "FAVORITE -151..-400 at the EARLY price"),),
                  placebo=(("OWN top-3 minutes man sat the last game", True), ("... NOT on a second night", True),
                           ("... one man", True), ("... two or more", True)))
    O.p("\n== the dog, season by season, at the early price: the cell against the dogs whose three all played")
    for s in sorted({r["s"] for r in C["EVERY side"]}):
        def roi(nm):
            rs = [r for r in C[nm] if r["s"] == s and 100 <= r["eo"] <= 350]
            return (sum(lib.profit(r["won"], lib.dec(r["eo"])) for r in rs) / len(rs) * 100, len(rs)) if rs else (0.0, 0)
        a, b, c = roi("OWN top-3 minutes man sat the last game"), roi("all three played the last game"), roi("EVERY side")
        O.p(f"  {s}: the cell {a[0]:+6.1f}% on {a[1]:4d} | all three played {b[0]:+6.1f}% on {b[1]:4d} | every dog {c[0]:+6.1f}% on {c[1]:4d}"
            f" | {'UNDER' if a[0] < b[0] else 'over'}")
    O.save()


def f8():
    d1set = st.d1()
    raw = sd.load_games("ncaab")
    far = {gid for gid, g in raw.items() if g.get("city") in S.ISLAND and (str(g.get("neutral")) == "1" or (g.get("country") or "USA") not in ("", "USA"))}
    near = {gid for gid, g in raw.items() if str(g.get("neutral")) == "1" and gid not in far}
    tz = {gid: lib.num(g.get("tzo")) for gid, g in raw.items()}
    pv = st.prevs("ncaab")

    def back(g, t, pool):
        p = pv.get((g["id"], t))
        return p if p and p["id"] in pool and g["id"] not in far and g["id"] not in near and S.hours(p, g) <= 12 * 24 else None

    def flags(g, side, me, th):
        a, b = back(g, me, far), back(g, th, far)
        c, d = back(g, me, near), back(g, th, near)
        out = []
        if a and not b:
            out.append("FIRST GAME BACK FROM AN ISLAND / OVERSEAS TOURNAMENT")
            z1, z2 = tz.get(a["id"]), tz.get(g["id"])
            if z1 is not None and z2 is not None:
                out.append("... 2+ time zones from tonight's floor" if abs(z1 - z2) >= 2 else "... inside a time zone of tonight's floor")
            out.append("... November / December" if g["start"][5:7] in ("11", "12") else "... later")
        if b and not a:
            out.append("ACROSS: facing a team in its first game back from an island")
        if c and not d and not a and not b:
            out.append("CONTROL: first game back from a MAINLAND neutral-site game")
            out.append("control ... at home" if side == "home" else "control ... on the road")
        if d and not c and not a and not b:
            out.append("CONTROL ACROSS: facing a team back from a mainland neutral site")
        return out
    O, R = y.run_rows("fx8_ncaab_back_from_the_islands_against_the_control", "ncaab", flags, d1set=d1set, bands=BANDS)
    # an ATS placebo: the same count of random spread sides out of the same months
    for nm in ("FIRST GAME BACK FROM AN ISLAND / OVERSEAS TOURNAMENT", "CONTROL: first game back from a MAINLAND neutral-site game"):
        rs = [r["ats"] for r in R.c[nm] if r["ats"] is not None]
        pool = [r["ats"] for r in R.c["POOL every side"] if r["ats"] is not None]
        got = sum(rs) / len(rs)
        rnd = random.Random(11)
        hit = sum(1 for _ in range(2000) if sum(rnd.sample(pool, len(rs))) / len(rs) <= got)
        O.p(f"ATS placebo, {nm}: {got * 100:+.1f}% on {len(rs)} - {hit} of 2000 random sets of spread sides did as badly")
        by = defaultdict(list)
        for r in R.c[nm]:
            if r["ats"] is not None:
                by[r["s"]].append(r["ats"])
        O.p("   by season " + " ".join(f"{s % 100}:{sum(v) / len(v) * 100:+.0f}/{len(v)}" for s, v in sorted(by.items())))
    O.save()


RUN = {"f1": f1, "f1b": f1b, "fx8": f8}

if __name__ == "__main__":
    for a in sys.argv[1:] or list(RUN):
        RUN[a]()
