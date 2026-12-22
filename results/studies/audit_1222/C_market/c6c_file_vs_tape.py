"""C6c - THE GAME FILE'S SPREAD ROW AGAINST THE TAPE (this season, games the tape followed to the tip).
Where the file's number / juice is not the tape's last pre-game row: is it a row the tape saw AFTER the start (an in-game
number), an EARLIER pre-game row, or neither? Then the file's juice bands split by "file = the pre-game close" or not -
which rows make "the cheap side covers more" (c6's control). And what it does to a spread grade: the pool's record this
season graded on the file's number vs the tape's true close.
python results/studies/audit_1222/C_market/c6c_file_vs_tape.py"""
import glob
import json
import os
from collections import defaultdict

import clib as c

say = c.Out("c6c_file_vs_tape.out")
TP = c.tape()


def band(o):
    return "-107 or cheaper" if o >= -107 else "-108..-112" if o >= -112 else "-113..-115" if o >= -115 else "-116 or worse"


for lg in ("ncaab", "nba", "ncaaf", "nfl", "nhl"):
    G = c.games(lg, years=("2026",))
    kinds = defaultdict(int)
    cells = {True: defaultdict(lambda: [0, 0]), False: defaultdict(lambda: [0, 0])}
    late_ml = n_ml = 0
    ex = []
    for gid, g in G.items():
        if g["status"] != "final" or gid not in TP or not g["home_score"]:
            continue
        tr = TP[gid]
        # the moneyline: is the file's "close" a pre-game price?
        clm = c.close(tr, "h")
        if clm and g.get("ml_home") and g.get("ml_away"):
            n_ml += 1
            try:
                if (float(g["ml_home"]), float(g["ml_away"])) != (float(clm["h"]), float(clm["a"])):
                    late_ml += 1
            except Exception:
                pass
        if lg == "nhl" or not g.get("spread_home") or not g.get("spread_home_odds") or not g.get("spread_away_odds"):
            continue
        cl = c.close(tr, "sp")
        if not cl or not cl.get("spo") or None in cl["spo"]:
            continue
        try:
            f = (float(g["spread_home"]), float(g["spread_home_odds"]), float(g["spread_away_odds"]))
        except Exception:
            continue
        key = lambda r: (float(r["sp"]), float(r["spo"][0]), float(r["spo"][1]))
        start = cl.get("s") or g["start"]
        pre = [key(r) for r in tr if r["t"] < start and c.ok(r, "sp") and r.get("spo") and None not in r["spo"]]
        post = [key(r) for r in tr if r["t"] >= start and c.ok(r, "sp") and r.get("spo") and None not in r["spo"]]
        if f == key(cl):
            k = "the pre-game close"
        elif f in post:
            k = "a row the tape saw AFTER the start"
        elif f in pre:
            k = "an earlier pre-game row"
        else:
            k = "on no tape row"
        kinds[k] += 1
        if k != "the pre-game close" and len(ex) < 4:
            ex.append(f"{g['away_name']} @ {g['home_name']} {g['start'][:10]}: file {f}, tape close {key(cl)}, final {g['home_score']}-{g['away_score']}")
        m = float(g["home_score"]) - float(g["away_score"])
        for o, mm, ln in ((f[1], m, f[0]), (f[2], -m, -f[0])):
            if mm + ln != 0:
                cells[k == "the pre-game close"][band(o)][0] += 1
                cells[k == "the pre-game close"][band(o)][1] += (mm + ln) > 0
    say(f"== {lg}: the file's moneyline is NOT the tape's last pre-game price in {late_ml} of {n_ml} games")
    if kinds:
        tot = sum(kinds.values())
        say("  the file's spread row is: " + ", ".join(f"{k} {v} ({v / tot * 100:.0f}%)" for k, v in sorted(kinds.items(), key=lambda x: -x[1])))
        for flag, nm in ((True, "file = the pre-game close"), (False, "file is something else")):
            say(f"  {nm:28s} cover by the FILE's juice: " + " | ".join(
                f"{b}: {cells[flag][b][1] / cells[flag][b][0] * 100:.1f}% of {cells[flag][b][0]}"
                for b in ("-107 or cheaper", "-108..-112", "-113..-115", "-116 or worse") if cells[flag][b][0]))
        for e in ex:
            say("    e.g. " + e)

# the pool this season: graded on the file's number vs the tape's true close
say("")
pool = []
for f in sorted(glob.glob(os.path.expanduser("~/.cache/d503_daily1217/rows/s?.jsonl"))):
    for ln in open(f):
        r = json.loads(ln)
        if r["date"] >= "2026-11-01" and r.get("line") is not None and r["gid"] in TP and r.get("result") in ("won", "lost"):
            pool.append(r)
w_file = w_tape = n = diff = 0
allw_f = allw_t = alln = alld = 0
for r in pool:
    cl = c.close(TP[r["gid"]], "sp")
    if not cl:
        continue
    ln = float(cl["sp"]) if r["side"] == "home" else -float(cl["sp"])
    m = (float(r["hs"]) - float(r["as"])) * (1 if r["side"] == "home" else -1)
    tw = 1 if m + ln > 0 else 0.5 if m + ln == 0 else 0
    fw = 1 if r["result"] == "won" else 0
    alln += 1
    allw_f += fw
    allw_t += tw
    alld += ln != r["line"]
    if (r.get("spread_stack") or 0) >= 0.05 - 1e-9:
        n += 1
        w_file += fw
        w_tape += tw
        diff += ln != r["line"]
say(f"THE STACK POOL THIS SEASON (to 12/16): on the file's number {w_file} of {n}; on the tape's true pre-game close {w_tape} of {n} "
    f"(the number differs on {diff})")
say(f"every spread side this season: the file's number differs from the tape's close on {alld} of {alln} sides; covered "
    f"{allw_f / alln * 100:.1f}% on the file's, {allw_t / alln * 100:.1f}% on the tape's")
say.save()
