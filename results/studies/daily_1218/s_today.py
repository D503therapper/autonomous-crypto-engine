"""12/18 daily studies - three NEW reads on the 12/5 rig (daily_1205/s_today.py: every finished game oldest first,
the player boxes, ESPN's close at its own juice, the open beside it, regular season, nothing from after the game).
Each checked against SPORTS_FINDINGS.md first (0 hits for "long night", a player's big night, the first night's
result on a back-to-back). Cells fixed before the run.

  s2  NBA/NHL/CBB  THE LONG NIGHT: all three top-minutes men played the last game and one played 120%+ of his usual
                   minutes (the mirror of the 12/5 short night - an overtime, a short bench, a coach riding a man)
  s3  NBA/CBB      THE MAN WHO WENT OFF: the top scorer (12+ a game) scored 175%+ of his average the last game
                   (the mirror of the 12/5 quiet night)
  s4  NHL/NBA      THE BACK-TO-BACK BY WHAT HAPPENED THE FIRST NIGHT (tonight's Hurricanes: lost 1-0 in Utah last
                   night, a -120 favorite in Denver tonight): the rested side against a team on its second night
                   that WON / LOST / lost by 3+ goals (15+ points) / was shut out the night before
python results/studies/daily_1218/s_today.py [s2 s3 s4]"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "daily_1205"))
import lib  # noqa: E402
lib.OUT = HERE
import st  # noqa: E402
import s_today as T  # noqa: E402

men, last_game, run, mar, hours = T.men, T.last_game, T.run, T.mar, T.hours
B2B = 29.0


def s2():
    for lg, mn, days, d1set, box in (("nba", 8, 5, None, False), ("nhl", 10, 5, None, True), ("ncaab", 5, 8, "d1", True)):
        d1 = st.d1() if d1set else None
        M = men(lg, mn)

        def make(g, side, me, th, r, hist, M=M, days=days):
            out = []
            for who, t in (("WE", me), ("ACROSS: THEY", th)):
                x, p = M.get((g["id"], t)), last_game(hist, g, t, days)
                if not x or not p:
                    continue
                t3 = x["top3"]
                if any(v["last"] is None for v in t3.values()):
                    continue
                long_ = [v for v in t3.values() if v["last"][0] >= 1.2 * v["avg"]]
                if not long_:
                    continue
                out.append(f"{who} LONG NIGHT: a top-3 minutes man played 120%+ of his minutes last game")
                out.append(f"{who} long night, the team {'won' if mar(p, t) > 0 else 'lost'} that game")
                if hours(p, g) <= 54:
                    out.append(f"{who} long night, playing again inside 2 days")
                if hours(p, g) <= B2B:
                    out.append(f"{who} long night, the second night of a back-to-back")
                if len(long_) >= 2:
                    out.append(f"{who} long night for two or more of the three")
            return out
        run(f"s2_{lg}_the_long_night", lg, make, d1, box=box)


def s3():
    for lg, mn, days, d1set, box in (("nba", 8, 5, None, False), ("ncaab", 5, 8, "d1", True)):
        d1 = st.d1() if d1set else None
        M = men(lg, mn, share=0.6)

        def make(g, side, me, th, r, hist, M=M, days=days):
            out = []
            for who, t in (("WE", me), ("ACROSS: THEY", th)):
                x, p = M.get((g["id"], t)), last_game(hist, g, t, days)
                if not x or not p:
                    continue
                sc = x["scorer"]
                if sc["last"] is None or sc["ppg"] < 12:
                    continue
                if sc["last"][1] >= 1.75 * sc["ppg"]:
                    out.append(f"{who} WENT OFF: the top scorer (12+ a game) scored 175%+ of his average last game")
                    out.append(f"{who} went off, the team {'won' if mar(p, t) > 0 else 'lost'} that game")
                    if sc["last"][1] >= 2.0 * sc["ppg"]:
                        out.append(f"{who} went off: double his average or more")
            return out
        run(f"s3_{lg}_the_man_who_went_off", lg, make, d1, box=box)


def s4():
    for lg, big in (("nhl", 3), ("nba", 15)):
        def make(g, side, me, th, r, hist, big=big, lg=lg):
            out = []
            pm, pt = last_game(hist, g, me, 30), last_game(hist, g, th, 30)
            if not pm or not pt:
                return out
            me_b2b, th_b2b = hours(pm, g) <= B2B, hours(pt, g) <= B2B
            for who, t, p, on, other in (("ACROSS: THEY", th, pt, th_b2b, me_b2b), ("WE", me, pm, me_b2b, th_b2b)):
                if not on or other:
                    continue                              # (one team on its second night, the other rested)
                m = mar(p, t)
                out.append(f"{who} on the second night, the other side rested")
                out.append(f"{who} second night, {'WON' if m > 0 else 'LOST'} the first night")
                if m <= -big:
                    out.append(f"{who} second night, lost the first by {big}+")
                if m >= big:
                    out.append(f"{who} second night, won the first by {big}+")
                sc = (p["hs"] if p["home"] == t else p["as"])
                if lg == "nhl" and sc == 0:
                    out.append(f"{who} second night, shut out the first night")
                if lg == "nhl" and abs(m) == 1:
                    out.append(f"{who} second night, a one-goal game the first night ({'won' if m > 0 else 'lost'})")
            return out
        run(f"s4_{lg}_the_back_to_back_by_the_first_night", lg, make, None)


if __name__ == "__main__":
    want = sys.argv[1:] or ["s2", "s3", "s4"]
    for k in want:
        globals()[k]()
    src = os.path.join(os.path.dirname(HERE), "daily_1205")      # (the 12/5 writer saves beside itself - bring ours home)
    for fn in os.listdir(src):
        if fn.startswith(("s2_", "s3_", "s4_")) and any(w in fn for w in ("long_night", "went_off", "first_night")):
            os.replace(os.path.join(src, fn), os.path.join(HERE, fn))
