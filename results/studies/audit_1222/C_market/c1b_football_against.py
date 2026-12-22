"""C1b - the football board picks whose price had got LONGER from the tape's first number of the week to the post (c1 B:
5-19 live). What the engine's own drift stamp (from its "fair open") said on the same legs - did the built -4 see the move?
python results/studies/audit_1222/C_market/c1b_football_against.py"""
import json
import os

import clib as c

say = c.Out("c1b_football_against.out")
R = json.load(open(os.path.join(c.HERE, "c1_rows.json")))
P = json.load(open(os.path.join(c.DATA, "picks.json")))
leg = {(p["date"], l.get("team")): (l, p) for p in P for l in p["legs"]}
J = {(j["date"], j["team"]): j for j in json.load(open(os.path.join(c.DATA, "pick_journal.json")))}
rows = []
for r in R:
    j = J.get((r["date"], r["team"]))
    if not j or j["league"] not in ("nfl", "ncaaf") or r["market"] != "ml" or not r.get("p") or "open" not in r["p"] or "post" not in r["p"]:
        continue
    m = (r["p"]["post"] - r["p"]["open"]) * 100
    l, p = leg.get((r["date"], r["team"]), ({}, {}))
    rows.append((m, r, j, l.get("drift")))
for nm, fn in (("got LONGER 1+ pt since the tape's first number", lambda m: m <= -1), ("inside a point", lambda m: -1 < m < 1),
               ("got SHORTER 1+", lambda m: m >= 1)):
    v = [x for x in rows if fn(x[0])]
    pf = [(c.dec(x[2]["odds"]) - 1) if x[1]["won"] else -1.0 for x in v]
    u = sum(x[2]["units"] for x in v)
    w = sum(x[2]["units"] * y for x, y in zip(v, pf))
    seen = sum(1 for x in v if x[3] is not None and x[3] >= 0.02)
    say(f"{nm}: {c.fmt(pf)}; {w:+.1f}u on {u:.1f}u; the engine's own drift stamp read 2+ points against on {seen} of {len(v)}")
    if fn(-5):
        for m, r, j, d in sorted(v, key=lambda x: x[2]["date"]):
            say(f"   {j['date']} {j['league']:5s} {j['kind']:5s} {j['team']:18s} {j['odds']:+5d} {j['units']}u {'W' if r['won'] else 'L'}  "
                f"first number {r['odds'].get('open')}, moved {m:+.1f} pts, engine drift stamp {d}")
say.save()
