"""C3b - the stack pool's number hour by hour this season (our tape): hours before 8 AM Pacific of game day ->
how many of the pool's games have a number up, and how much better that number is than the 8 AM one (signed: pool sides +,
their mirror sides the other way; one row a game). Then the same for the 41 live POSTED stack plays (pick_journal).
python results/studies/audit_1222/C_market/c3b_hours.py"""
import glob
import json
import os
from datetime import timedelta

import clib as c

say = c.Out("c3b_hours.out")
TP = c.tape()
games = {}
for f in sorted(glob.glob(os.path.expanduser("~/.cache/d503_daily1217/rows/s?.jsonl"))):
    for ln in open(f):
        r = json.loads(ln)
        if r["date"] < "2026-11-01" or r.get("line") is None or r["gid"] not in TP:
            continue
        s = r.get("spread_stack") or 0.0
        if abs(s) >= 0.05 - 1e-9:
            if s > 0 or r["gid"] not in games:
                games[r["gid"]] = (r, 1 if s > 0 else -1)
say(f"games this season with a side at +0.05 or more (or its mirror): {len(games)}")


def num(row, side):
    return float(row["sp"]) if side == "home" else -float(row["sp"])


say(f"{'look':28s} {'up':>4s} {'vs 8 AM':>8s} {'better/same/worse':>18s} {'vs close':>9s}")
for hrs, nm in ((20, "noon PT the day before"), (16, "4 PM PT the day before"), (14, "6 PM PT"), (12, "8 PM PT"), (10, "10 PM PT"),
                (8, "midnight PT"), (4, "4 AM PT"), (2, "6 AM PT"), (0, "8 AM PT (the board)"), (-2, "10 AM PT"), (-4, "noon PT")):
    v, vc = [], []
    for gid, (r, sg) in games.items():
        tr = TP[gid]
        d = (c.T(r["start"]) - timedelta(hours=8)).strftime("%Y-%m-%d")
        am = c.at(tr, d + "T16:10Z", "sp")
        lk = c.at(tr, c.iso(c.T(d + "T16:10Z") - timedelta(hours=hrs)), "sp")
        cl = c.close(tr, "sp")
        if not (am and lk and cl) or lk["t"] > cl["t"]:
            continue
        v.append((num(lk, r["side"]) - num(am, r["side"])) * sg)
        vc.append((num(lk, r["side"]) - num(cl, r["side"])) * sg)
    if v:
        say(f"{nm:28s} {len(v):4d} {sum(v) / len(v):+8.2f} {str(sum(1 for x in v if x > 0)) + '/' + str(sum(1 for x in v if x == 0)) + '/' + str(sum(1 for x in v if x < 0)):>18s} {sum(vc) / len(vc):+9.2f}")

J = [j for j in json.load(open(os.path.join(c.DATA, "pick_journal.json")))
     if j.get("market") == "spread" and j.get("league") == "ncaab" and j.get("result") in ("won", "lost")]
say("")
say(f"THE {len(J)} POSTED stack plays (the journal): the number we took against the tape's earlier looks")
for hrs, nm in ((16, "4 PM PT the day before"), (12, "8 PM PT"), (10, "10 PM PT"), (4, "4 AM PT")):
    v, cv_e, cv_o = [], 0.0, 0.0
    for j in J:
        tr = TP.get(j["game_id"])
        if not tr:
            continue
        side = "home" if j["home"] else "away"
        lk = c.at(tr, c.iso(c.T(j["posted"]) - timedelta(hours=hrs - 0)), "sp") if j["posted"][11:13] in ("15", "16") else None
        if lk is None:
            continue
        e = num(lk, side)
        v.append(e - j["line"])
        m = j["margin"]
        cv_e += 1 if m + e > 0 else 0.5 if m + e == 0 else 0
        cv_o += 1 if m + j["line"] > 0 else 0.5 if m + j["line"] == 0 else 0
    if v:
        say(f"  {nm:24s} n {len(v)} (posted on the 8 AM board): the earlier number {sum(v) / len(v):+.2f} pts better "
            f"(better {sum(1 for x in v if x > 0)} / same {sum(1 for x in v if x == 0)} / worse {sum(1 for x in v if x < 0)}); "
            f"covers at the earlier number {cv_e:.1f}, at ours {cv_o:.1f}")
say.save()
