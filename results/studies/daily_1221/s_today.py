"""12/21 daily studies - S2, one NEW read on the 12/5 rig (daily_1205/s_today.py: every finished game oldest first,
the player boxes, ESPN's close at its own juice, the open beside it, regular season). Checked against
SPORTS_FINDINGS.md first: the missing top scorer was read at the close as ONE cell (11/13 - the side ACROSS him), the
man who sat the LAST game at the early price (12/2), the back-to-back by hours / by the first night (12/15, 12/18) -
never the back-to-back spot BY WHO PLAYS FOR THE DOG TONIGHT. Cells fixed before the run.

  s2  NBA / NHL   THE KNICKS SPOT (tonight's ⭐: a rested dog against a favorite on its second night, with the dog's
                  own top scorer and three more guards OUT): the rested side against a team on its second night,
                  split by whether OUR top scorer / our top-3 minutes men are in TONIGHT's box.
                  TONIGHT'S BOX IS KNOWN AT THE TIP - at the close the price has it; at the open it is news the price
                  may not have yet (a look-ahead cell, said so) - the Knicks' men were on the report before 8 AM.
python results/studies/daily_1221/s_today.py"""
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "daily_1205"))
import lib  # noqa: E402
import st  # noqa: E402
import s_today as T  # noqa: E402

last_game, run, hours = T.last_game, T.run, T.hours
B2B = 29.0


def men_now(lg, min_games, share=0.5):
    """{(gid, team): {top3_in: how many of the three top-minutes men are in TONIGHT's box, scorer_in, scorer_last}}
    - the men by the season's boxes BEFORE tonight (the 12/5 `men`), plus tonight's box."""
    rows = lib.box_rows(lg)
    out, logs = {}, defaultdict(list)

    def played(bx, t):
        p = {}
        for r in (bx or {}).get(str(t), []):
            if lg == "nhl":
                if (r.get("group") or "").lower().startswith("goal") or (r.get("pos") or "") == "G":
                    continue
                m = lib.toi(r["st"].get("timeOnIce")) or 0.0
                pts = float(r["st"].get("goals") or 0) + float(r["st"].get("assists") or 0)
            else:
                try:
                    m, pts = float(r["st"].get("minutes") or 0), float(r["st"].get("points") or 0)
                except (TypeError, ValueError):
                    m, pts = 0.0, 0.0
            if m > 0:
                p[r["pid"]] = (m, pts)
        return p
    for g in st.full(lg):
        bx = rows.get(g["id"])
        for t in (g["home"], g["away"]):
            lg_ = logs[(g["season"], t)]
            now = played(bx, t)
            if len(lg_) >= min_games and len(now) >= 5:
                tot = defaultdict(lambda: [0, 0.0, 0.0])
                for gm in lg_:
                    for p, (m, pts) in gm.items():
                        x = tot[p]
                        x[0] += 1
                        x[1] += m
                        x[2] += pts
                reg = [p for p in tot if tot[p][0] >= share * len(lg_)]
                top3 = sorted(reg, key=lambda p: -tot[p][1] / tot[p][0])[:3]
                if len(top3) == 3:
                    sc = max(reg, key=lambda p: tot[p][2] / tot[p][0])
                    out[(g["id"], t)] = dict(top3_in=sum(p in now for p in top3), scorer_in=sc in now,
                                             scorer_last=sc in lg_[-1], top3_last=sum(p in lg_[-1] for p in top3))
            if g["stype"] == "2" and len(now) >= 5:
                lg_.append(now)
    return out


def s2():
    for lg, mn in (("nba", 8), ("nhl", 10)):
        M = men_now(lg, mn)

        def make(g, side, me, th, r, hist, M=M):
            out = []
            x = M.get((g["id"], me))
            pm, pt = last_game(hist, g, me, 30), last_game(hist, g, th, 30)
            if not x or not pm or not pt:
                return out
            me_b2b, th_b2b = hours(pm, g) <= B2B, hours(pt, g) <= B2B
            sit = not x["scorer_in"]
            new = sit and x["scorer_last"]
            out.append("OUR TOP SCORER " + ("SITS tonight" if sit else "plays tonight"))
            if new:
                out.append("our top scorer sits tonight and PLAYED the last game (new)")
            if x["top3_in"] <= 1:
                out.append("two or more of our top-3 minutes men sit tonight")
            if th_b2b and not me_b2b:
                out.append("THE SPOT: we rested, they on the second night")
                out.append("the spot, our top scorer " + ("SITS tonight" if sit else "plays tonight"))
                if new:
                    out.append("the spot, our top scorer sits tonight and played the last game (new)")
                out.append("the spot, " + ("all three of our top-3 minutes men play" if x["top3_in"] == 3 else "one or more of our top-3 minutes men sit"))
            return out
        run(f"s2_{lg}_the_rested_side_against_a_second_night_by_who_plays_for_us_tonight", lg, make, None, box=(lg == "nhl"))


if __name__ == "__main__":
    s2()
    src = os.path.join(os.path.dirname(HERE), "daily_1205")      # (the 12/5 writer saves beside itself - bring ours home)
    for fn in os.listdir(src):
        if fn.startswith("s2_") and "by_who_plays_for_us_tonight" in fn:
            os.replace(os.path.join(src, fn), os.path.join(HERE, fn))
