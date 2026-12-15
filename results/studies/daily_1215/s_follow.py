"""12/15 daily studies - the follow-ups on the one cell that moved (S2 / S3: an NBA back-to-back that opened with a DAY
game does not play like a back-to-back).

  f1  NBA  WHY: the 12/1 study's mechanism was the rest night - a top-3 minutes man who played last night sits 29.9% of
           second nights. Does he sit after a DAY game? (y.top_men - the three top-minutes men who PLAYED the team's
           last game; how many sat tonight - by when the first game was played.) And the seasons, the home / road
           split and the dose (the first game's local start hour) of the dog on its own second night at the early price.
python results/studies/daily_1215/s_follow.py [f1]"""
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
import importlib.util  # noqa: E402
_sp = importlib.util.spec_from_file_location("s_1215", os.path.join(HERE, "s_today.py"))
t = importlib.util.module_from_spec(_sp)          # today's s_today (it sets the cache and the 12/2 machinery's path)
_sp.loader.exec_module(t)
import lib  # noqa: E402,F401
import h  # noqa: E402
import st  # noqa: E402
import y  # noqa: E402
t2 = t.t2                                         # the 12/2 run's s_today (early_rows / early_print)


def f1():
    O = h.Out("f1_nba_the_second_night_after_a_day_game_who_sits_and_the_dose", (2021, 2023), [2024, 2025, 2026])
    ck, tm = t.clocks("nba"), y.top_men("nba")
    sat = defaultdict(lambda: [0, 0, 0])            # cell -> [team-games, men, men who sat]
    for g in st.full("nba"):
        if g["stype"] != "2":
            continue
        for tm_ in (g["home"], g["away"]):
            a, m = ck.get((g["id"], tm_)), tm.get((g["id"], tm_))
            if not a or not m or a[0] is None:
                continue
            if a[0] > t.B2B:
                k = "not a second night"
            elif a[1] is None:
                continue
            else:
                k = "second night | first game at NIGHT" if (a[1] >= t.NIGHT_H or a[1] < 4) else "second night | first game a DAY game"
            sat[k][0] += 1
            sat[k][1] += 3
            sat[k][2] += m[1]
            if m[1]:
                sat[k + " | team-games with 1+ of the three sitting"][0] += 1
    O.p("== a top-3 minutes man who PLAYED the team's last game - how often he sits tonight (the box, 2016-26)")
    for k in sorted(sat):
        v = sat[k]
        if v[1]:
            O.p(f"{k:60s} team-games {v[0]:6d}  men {v[1]:6d}  sat {v[2]:5d}  {v[2] / v[1] * 100:5.1f}%")
        else:
            O.p(f"{k:60s} team-games {v[0]:6d}")
    C = defaultdict(list)
    for g, side, me, th, row in t2.early_rows("nba"):
        a, m = ck.get((g["id"], me)), tm.get((g["id"], me))
        C["EVERY side"].append(row)
        if not a or a[0] is None or a[0] > t.B2B or a[1] is None:
            continue
        night = a[1] >= t.NIGHT_H or a[1] < 4
        w = "NIGHT" if night else "DAY"
        C[f"OWN second night | first game {w}"].append(row)
        C[f"OWN second night | first game {w} | tonight {'at home' if side == 'home' else 'on the road'}"].append(row)
        if not night:
            C["OWN second night | first game DAY | it started " + ("before 2 PM local" if a[1] < 14 else "2 PM to 5 PM local")].append(row)
        else:
            C["OWN second night | first game NIGHT | it started " + ("5 PM to 7 PM local" if a[1] < 19 else "7 PM on")].append(row)
        if m:
            C[f"OWN second night | first game {w} | " + ("all three top-minutes men play tonight" if m[1] == 0 else "one of them sits tonight (LOOK-AHEAD)")].append(row)
    t2.early_print(O, C, t2.BANDS_E + ((-400, 350, "EVERY PRICE -400..+350 at the EARLY price"),),
                   placebo=(("OWN second night | first game DAY", False), ("OWN second night | first game NIGHT", True)))
    O.p(f"cells: {len(C)} names x 3 bands")
    open(os.path.join(HERE, O.tag + "_out.txt"), "w").write("\n".join(O.lines) + "\n")


RUN = {"f1": f1}

if __name__ == "__main__":
    for a in sys.argv[1:] or sorted(RUN):
        RUN[a]()
