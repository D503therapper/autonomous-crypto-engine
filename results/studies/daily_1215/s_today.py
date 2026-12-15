"""12/15 daily studies - the day's NEW reads (each checked against SPORTS_FINDINGS.md first). Cells fixed before the
run; nothing from after the game; regular season. The machinery is the 12/1-12/2 runs' (results/studies/daily_1202:
lib / h / st / y.run_rows - wins against the no-vig close, train / held, ESPN's open, every season, a price-matched
placebo, the ATS line; s_today.early_rows + early_print - the paid 8 AM look where we hold it / ESPN's open 2023-26).

THE ONE NEW VARIABLE (asked by the 12/15 board - the Flames +136 2u Dog: the Sabres' "back-to-back" opened with a
2 PM Eastern game, 29 hours before tonight's puck): the engine reads a back-to-back as ONE fact - the last game
started inside 29 hours. It has never read WHEN the first game was played: a night game (the turnaround is 22-24
hours and the team flew overnight) or a day game (26-29 hours and a night in bed). The file has the back-to-back by
where (11/4), by the dog's own clock (11/29) and by the second night's price (12/1) - never by the first game's
start. FIRST GAME = the team's last game, inside 29 hours; NIGHT = it started at 5 PM or later on its own building's
clock (the row's tzo), DAY = before 5 PM.

  s1  NHL  the RESTED side (36+ hours since its last start, or no game yet) against a team on a back-to-back - the
           built +3 on the hockey dog score and the 💎 max play's spot - by the first game's start; and the side ON
           the back-to-back against a rested team (the built -3 on a dog), the same split
  s2  NBA  the same two reads (the rested dog vs a back-to-back: the 9/30 fatigue weight)
  s3  NHL + NBA, the EARLY price (the number the board bets): the same cells at the paid 8 AM look / ESPN's open -
           the NBA dog on its OWN second night is the built 12/1 -1
python results/studies/daily_1215/s_today.py [s1 s2 s3]"""
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("STUDY_CACHE", os.path.join(os.path.expanduser("~"), ".cache", "d503_daily1215"))   # today's files
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "daily_1202"))
import lib  # noqa: E402
import h  # noqa: E402
import st  # noqa: E402
import y  # noqa: E402
import s_today as t2  # noqa: E402  (early_rows / early_print)

B2B, RESTED, NIGHT_H = 29.0, 36.0, 17.0


def _save(O):
    open(os.path.join(HERE, O.tag + "_out.txt"), "w").write("\n".join(O.lines) + "\n")


def clocks(lg):
    """{(gid, team): (hours since the team's last start or None, the first game's local start hour or None)}"""
    pv = st.prevs(lg)
    out = {}
    for g in st.full(lg):
        for t in (g["home"], g["away"]):
            p = pv.get((g["id"], t))
            if not p:
                out[(g["id"], t)] = (None, None)
                continue
            hrs = y.hours(p, g)
            loc = None
            if p.get("tzo") is not None:
                loc = (int(p["start"][11:13]) + int(p["start"][14:16]) / 60 + p["tzo"]) % 24
            out[(g["id"], t)] = (hrs, loc)
    return out


def cells(ck, g, me, th):
    a, b = ck.get((g["id"], me)), ck.get((g["id"], th))
    if a is None or b is None:
        return []
    out = []
    rest_me, rest_th = a[0] is None or a[0] > RESTED, b[0] is None or b[0] > RESTED
    for tag, mine, other_rested in (("RESTED vs a back-to-back", b, rest_me), ("ON a back-to-back vs a rested team", a, rest_th)):
        if mine[0] is None or mine[0] > B2B or not other_rested:
            continue
        out.append(f"{tag} | ALL")
        if mine[1] is None:
            out.append(f"{tag} | no clock on the row")
            continue
        night = mine[1] >= NIGHT_H or mine[1] < 4
        out.append(f"{tag} | first game at NIGHT (5 PM on)" if night else f"{tag} | first game a DAY game (before 5 PM)")
        out.append(f"{tag} | turnaround " + ("under 21h (night, then a matinee)" if mine[0] < 21 else
                                             "21-25h (night to night)" if mine[0] <= 25 else "over 25h (the first game started earlier)"))
    if a[0] is not None and a[0] <= B2B and b[0] is not None and b[0] <= B2B:
        out.append("BOTH on a back-to-back")
    return out


def run(lg, tag):
    ck = clocks(lg)
    O, R = y.run_rows(tag, lg, lambda g, side, me, th: cells(ck, g, me, th), train=(2018, 2022), held=[2023, 2024, 2025, 2026])
    O.p(f"cells: {len(R.c)} names x 2 bands x (the moneyline + the spread)")
    _save(O)
    stray = os.path.join(os.path.dirname(HERE), "daily_1202", tag + "_out.txt")     # (run_rows saves beside its own file)
    if os.path.exists(stray):
        os.remove(stray)


def s1():
    run("nhl", "s1_nhl_the_back_to_back_by_when_the_first_game_was_played")


def s2():
    run("nba", "s2_nba_the_back_to_back_by_when_the_first_game_was_played")


def s3():
    for lg in ("nhl", "nba"):
        O = h.Out(f"s3_{lg}_early_price_the_back_to_back_by_when_the_first_game_was_played", (2021, 2023), [2024, 2025, 2026])
        ck = clocks(lg)
        C = defaultdict(list)
        for g, side, me, th, row in t2.early_rows(lg):
            C["EVERY side"].append(row)
            for nm in cells(ck, g, me, th):
                C[nm].append(row)
            a = ck.get((g["id"], me))
            if a and a[0] is not None and a[0] <= B2B:           # the side's OWN second night, whoever it plays (12/1)
                C["OWN second night, whoever it plays | ALL"].append(row)
                if a[1] is not None:
                    night = a[1] >= NIGHT_H or a[1] < 4
                    C["OWN second night, whoever it plays | first game " + ("at NIGHT" if night else "a DAY game")].append(row)
        t2.early_print(O, C, t2.BANDS_E, placebo=(("RESTED vs a back-to-back | first game a DAY game (before 5 PM)", True),
                                                  ("RESTED vs a back-to-back | first game at NIGHT (5 PM on)", False),
                                                  ("ON a back-to-back vs a rested team | first game a DAY game (before 5 PM)", False),
                                                  ("OWN second night, whoever it plays | first game a DAY game", False),
                                                  ("OWN second night, whoever it plays | first game at NIGHT", True)))
        O.p(f"cells: {len(C)} names x 2 bands")
        _save(O)


RUN = {"s1": s1, "s2": s2, "s3": s3}

if __name__ == "__main__":
    for a in sys.argv[1:] or sorted(RUN):
        RUN[a]()
