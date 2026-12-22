"""C7 - IS THE GAME FILE'S "CLOSE" A PRE-GAME PRICE? (this season; the tape has a time on every row, the file does not)
Where the file's closing moneyline is not the tape's last pre-game row: the eventual WINNER's no-vig chance under the file's
price against the tape's. A later pre-game price drifts a hair toward the winner; an in-game one jumps. Also the file's
odds_time against the start, and how big the gaps are. Every league.
python results/studies/audit_1222/C_market/c7_close_leak.py"""
from collections import defaultdict

import clib as c

say = c.Out("c7_close_leak.out")
TP = c.tape()
for lg in ("ncaab", "nba", "nhl", "nfl", "ncaaf"):
    G = c.games(lg, years=("2026",))
    n = same = 0
    d, late, big = [], 0, 0
    after = 0
    bym = defaultdict(lambda: [0, 0])
    for gid, g in G.items():
        if g["status"] != "final" or gid not in TP or not g["home_score"] or g["home_score"] == g["away_score"]:
            continue
        cl = c.close(TP[gid], "h")
        try:
            fh, fa = float(g["ml_home"]), float(g["ml_away"])
        except Exception:
            continue
        if not cl or not fh or not fa:
            continue
        n += 1
        mth = g["start"][5:7]
        bym[mth][0] += 1
        if (fh, fa) == (float(cl["h"]), float(cl["a"])):
            same += 1
            continue
        bym[mth][1] += 1
        hw = float(g["home_score"]) > float(g["away_score"])
        pf = c.novig(fh, fa) if hw else c.novig(fa, fh)
        pt = c.novig(float(cl["h"]), float(cl["a"])) if hw else c.novig(float(cl["a"]), float(cl["h"]))
        d.append((pf - pt) * 100)
        big += abs(pf - pt) >= 0.05
        start = cl.get("s") or g["start"]
        if g.get("odds_time") and g["odds_time"] >= start:
            after += 1
        # is the file's price a row the tape saw after the start?
        if any(r["t"] >= start and c.ok(r, "h") and (float(r["h"]), float(r["a"])) == (fh, fa) for r in TP[gid]):
            late += 1
    nn, m, z = c.stat(d)
    say(f"{lg:6s} {n} games: the file's close = the tape's last pre-game price in {same}; different in {len(d)} "
        f"(by month " + ", ".join(f"{k}: {v[1]} of {v[0]}" for k, v in sorted(bym.items())) + ")")
    if d:
        say(f"       in those: the winner's chance under the file's price minus the tape's {m:+.2f} pts (t {z:+.1f}); "
            f"5+ points apart in {big}; the file's odds_time is at / after the start in {after}; the file's price is a row "
            f"the tape saw after the start in {late}")
say.save()
