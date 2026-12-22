"""C8 - THE WHOLE MARKET'S PATH THIS SEASON, IN THE BANDS THE ENGINE BETS (the tape 10/1 -> 12/22; the 11/19 table had six
weeks, this has twelve - two halves now: to 11/14 / 11/15 on). Every final game: the side's price at the tape's first look
the evening before (if up by 10 PM PT), at 8 AM PT, at the close; band by the 8 AM price. Move in no-vig points (+ = the
side got SHORTER after that look = the earlier price was the better one), and flat ROI at each look on the same sides.
python results/studies/audit_1222/C_market/c8_market_path.py"""
from collections import defaultdict
from datetime import timedelta

import clib as c

say = c.Out("c8_market_path.out")
TP = c.tape()
BANDS = (("fav -150..-101", -150, -101), ("dog +100..+150", 100, 150), ("dog +151..+350", 151, 350))
for lg in ("nhl", "nba", "ncaab", "nfl", "ncaaf"):
    G = c.games(lg, years=("2026",))
    cells = defaultdict(list)
    for gid, g in G.items():
        if g["status"] != "final" or gid not in TP or not g["home_score"] or g["home_score"] == g["away_score"]:
            continue
        tr = TP[gid]
        cl = c.close(tr, "h")
        if not cl:
            continue
        start = cl.get("s") or g["start"]
        d = (c.T(start) - timedelta(hours=8)).strftime("%Y-%m-%d")
        am = c.at(tr, d + "T16:10Z", "h")
        ev = c.at(tr, c.iso(c.T(d + "T16:10Z") - timedelta(hours=10)), "h")
        if not am or am["t"] > cl["t"]:
            continue
        hw = float(g["home_score"]) > float(g["away_score"])
        for side, won in (("home", hw), ("away", not hw)):
            o_am, x_am = c.ml(am, side)
            o_cl, x_cl = c.ml(cl, side)
            o_am, x_am, o_cl, x_cl = float(o_am), float(x_am), float(o_cl), float(x_cl)
            for nm, lo, hi in BANDS:
                if lo <= o_am <= hi:
                    rec = dict(won=won, am=o_am, cl=o_cl, mv=(c.novig(o_cl, x_cl) - c.novig(o_am, x_am)) * 100,
                               half="1" if d < "2026-11-15" else "2", home=side == "home")
                    if ev:
                        o_ev, x_ev = (float(v) for v in c.ml(ev, side))
                        rec["ev"] = o_ev
                        rec["mv_ev"] = (c.novig(o_am, x_am) - c.novig(o_ev, x_ev)) * 100
                    cells[nm].append(rec)
    say(f"== {lg}")
    for nm, _, _ in BANDS:
        for sub, fn in (("all", lambda r: True), ("  to 11/14", lambda r: r["half"] == "1"), ("  11/15 on", lambda r: r["half"] == "2"),
                        ("  home", lambda r: r["home"]), ("  road", lambda r: not r["home"])):
            v = [r for r in cells[nm] if fn(r)]
            if len(v) < 40:
                continue
            pf = lambda o, w: (c.dec(o) - 1) if w else -1.0
            mv = c.stat([r["mv"] for r in v])
            e = [r for r in v if "ev" in r]
            me = c.stat([r["mv_ev"] for r in e]) if e else (0, 0, 0)
            say(f"  {nm:15s} {sub:10s} n {len(v):4d}: 8 AM -> close {mv[1]:+.2f} pts (t {mv[2]:+.1f}); ROI at 8 AM "
                f"{sum(pf(r['am'], r['won']) for r in v) / len(v) * 100:+.1f}%, at the close {sum(pf(r['cl'], r['won']) for r in v) / len(v) * 100:+.1f}%"
                + (f" | 10 PM the night before -> 8 AM {me[1]:+.2f} pts (t {me[2]:+.1f}) on {len(e)}; ROI at 10 PM "
                   f"{sum(pf(r['ev'], r['won']) for r in e) / len(e) * 100:+.1f}% vs 8 AM {sum(pf(r['am'], r['won']) for r in e) / len(e) * 100:+.1f}%" if len(e) >= 40 else ""))
say.save()
