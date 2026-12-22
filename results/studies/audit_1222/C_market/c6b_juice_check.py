"""C6b - IS "THE CHEAP SIDE COVERS MORE" REAL OR A FILE ARTIFACT? (c6's control: every college hoops spread side at -107 or
cheaper covered 53.4%, at -116 or worse 42.8%.) The game file keeps ONE spread row a game with no time stamp of its own
(odds_time is the moneyline's); our tape has a time on every row. So: this season's college hoops games on the TAPE -
the last row before the tip (a true pre-game close), 1h before, and 8 AM - cover rate by the juice at that look; and the
game file's juice against the tape's close for the same games (same? swapped? later?).
python results/studies/audit_1222/C_market/c6b_juice_check.py"""
import os
from collections import defaultdict
from datetime import timedelta

import clib as c

say = c.Out("c6b_juice_check.out")
TP = c.tape()
for lg in ("ncaab", "nba", "ncaaf", "nfl"):
    G = c.games(lg, years=("2026",))
    say(f"== {lg}")
    for look in ("close", "1h before", "3h before", "8 AM PT"):
        cells = defaultdict(lambda: [0, 0.0])
        n = 0
        for gid, g in G.items():
            if g["status"] != "final" or gid not in TP or not g["home_score"]:
                continue
            tr = TP[gid]
            cl = c.close(tr, "sp")
            if not cl:
                continue
            start = cl.get("s") or g["start"]
            if look == "close":
                row = cl
            elif look == "1h before":
                row = c.at(tr, c.iso(c.T(start) - timedelta(hours=1)), "sp")
            elif look == "3h before":
                row = c.at(tr, c.iso(c.T(start) - timedelta(hours=3)), "sp")
            else:
                d = (c.T(start) - timedelta(hours=8)).strftime("%Y-%m-%d")
                row = c.at(tr, d + "T16:10Z", "sp")
            if not row or not row.get("spo") or None in row["spo"]:
                continue
            m = float(g["home_score"]) - float(g["away_score"])
            sp = float(row["sp"])
            n += 1
            for side, o, mm, ln in (("h", float(row["spo"][0]), m, sp), ("a", float(row["spo"][1]), -m, -sp)):
                v = mm + ln
                if v == 0:
                    continue
                b = "-107 or cheaper" if o >= -107 else "-108..-109" if o >= -109 else "-110" if o == -110 else \
                    "-111..-112" if o >= -112 else "-113..-115" if o >= -115 else "-116 or worse"
                cells[b][0] += 1
                cells[b][1] += v > 0
        say(f"  {look:10s} ({n} games): " + " | ".join(
            f"{b}: {cells[b][1] / cells[b][0] * 100:.1f}% of {cells[b][0]}" for b in
            ("-107 or cheaper", "-108..-109", "-110", "-111..-112", "-113..-115", "-116 or worse") if cells[b][0]))
    # the game file against the tape's close
    same = swap = other = numdiff = 0
    for gid, g in G.items():
        if gid not in TP or not g.get("spread_home_odds") or not g.get("spread_away_odds"):
            continue
        cl = c.close(TP[gid], "sp")
        if not cl or not cl.get("spo") or None in cl["spo"]:
            continue
        try:
            fo = (float(g["spread_home_odds"]), float(g["spread_away_odds"]))
            fs = float(g["spread_home"])
        except Exception:
            continue
        if fs != float(cl["sp"]):
            numdiff += 1
        if fo == tuple(float(x) for x in cl["spo"]):
            same += 1
        elif fo == tuple(float(x) for x in cl["spo"][::-1]) and fo[0] != fo[1]:
            swap += 1
        else:
            other += 1
    say(f"  the game file's spread juice vs the tape's last pre-game row: same {same}, swapped {swap}, different {other}; "
        f"the NUMBER differs in {numdiff}")
say.save()
