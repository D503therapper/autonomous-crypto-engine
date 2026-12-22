"""C1 / C2 (live) - THE PRICE WE TAKE, on our own line tape (10/1 -> 12/22, every graded unit pick in pick_journal.json).
For each pick: the first number on the tape (the open we saw), the tape at the post, +1h, +2h, the close (last row before
the start). Moneylines in points of no-vig win chance (+ = the market came TO our side after that look); spreads in points
of the number. ROI flat 1u at each look's price. What is NEW vs the 11/19 read: 120 -> ~235 picks, the college hoops
plays and the spread stack play (posted from 11/12) are in it.
python results/studies/audit_1222/C_market/c1_live_price.py"""
import json
import os
from collections import defaultdict
from datetime import timedelta

import clib as c

say = c.Out("c1_live_price.out")
TP = c.tape()
J = [j for j in json.load(open(os.path.join(c.DATA, "pick_journal.json")))
     if not j.get("lean") and j.get("result") in ("won", "lost") and j.get("units")]
P = json.load(open(os.path.join(c.DATA, "picks.json")))
side_of = {}
for p in P:
    for l in p["legs"]:
        side_of[(p["date"], l.get("game_id"), l.get("team"))] = (l.get("side"), l.get("start"), p)


def label(j, pk):
    k, lg = j["kind"], j["league"]
    if j["market"] == "spread":
        return "stack play (spread)" if lg == "ncaab" else "spread other"
    if k == "lock":
        return "lock"
    if k == "dog":
        return f"dog of the day {lg}"
    tags = [t for t in ("ncaab_play", "nba_fav", "nba_floor", "floor", "dog_play", "gap", "ncaab_max", "stack_play", "night")
            if pk.get(t)]
    if j["odds"] > 0:
        return f"play dog {lg}"
    return f"play fav {lg}"


rows = []
miss = 0
for j in J:
    key = (j["date"], j["game_id"], j["team"])
    if key not in side_of or j["game_id"] not in TP:
        miss += 1
        continue
    side, start, pk = side_of[key]
    tr = TP[j["game_id"]]
    posted = j.get("posted") or pk.get("posted")
    if not posted:
        miss += 1
        continue
    r = dict(j=j, side=side, lab=label(j, pk), posted=posted)
    won = j["result"] == "won"
    r["won"] = won
    need = "h" if j["market"] == "ml" else "sp"
    looks = {"open": c.first(tr, need), "post": c.at(tr, posted, need),
             "+1h": c.at(tr, c.iso(c.T(posted) + timedelta(hours=1)), need),
             "+2h": c.at(tr, c.iso(c.T(posted) + timedelta(hours=2)), need),
             "close": c.close(tr, need)}
    # never look past the start
    cl = looks["close"]
    for k in ("+1h", "+2h"):
        if looks[k] is not None and cl is not None and looks[k]["t"] > cl["t"]:
            looks[k] = cl
    r["looks"] = looks
    if j["market"] == "ml":
        r["p"] = {}
        r["o"] = {}
        for k, row in looks.items():
            m = c.ml(row, side)
            if m:
                r["p"][k] = c.novig(*m)
                r["o"][k] = m[0]
        r["o"]["ours"] = j["odds"]
    else:
        r["ln"] = {}
        r["o"] = {"ours": j["odds"]}
        for k, row in looks.items():
            if row and row.get("sp") is not None:
                ln = row["sp"] if side == "home" else -row["sp"]
                r["ln"][k] = ln
                spo = row.get("spo") or [None, None]
                r["o"][k] = spo[0] if side == "home" else spo[1]
        r["ln"]["ours"] = j["line"]
        r["margin"] = j.get("margin")
    rows.append(r)

say(f"graded unit picks in the journal: {len(J)}; on the tape with a side: {len(rows)} (no tape / no side: {miss})")
say(f"dates {min(r['j']['date'] for r in rows)} .. {max(r['j']['date'] for r in rows)}")


def pf(o, won):
    return (c.dec(o) - 1) if won else -1.0


def mltable(rs, title):
    say("")
    say(title)
    say(f"{'group':32s} {'n':>4s} {'open->post':>10s} {'post->+2h':>10s} {'post->close':>11s} {'shorter/same/longer':>20s} "
        f"{'ROI ours':>9s} {'ROI open':>9s} {'ROI +2h':>8s} {'ROI close':>9s}")
    groups = defaultdict(list)
    for r in rs:
        groups["ALL moneyline"].append(r)
        groups[r["lab"]].append(r)
        groups["  league " + r["j"]["league"]].append(r)
        groups["  " + ("dogs" if r["j"]["odds"] > 0 else "favorites")].append(r)
        u = r["j"]["units"]
        groups["  size " + ("½u" if u <= 0.5 else "1u" if u <= 1 else "2u+")].append(r)
        groups["  month " + r["j"]["date"][5:7]].append(r)
    for g in sorted(groups, key=lambda x: (x.startswith("  "), x)):
        gs = groups[g]
        if len(gs) < 5:
            continue

        def mv(a, b):
            v = [(x["p"][b] - x["p"][a]) * 100 for x in gs if a in x["p"] and b in x["p"]]
            return sum(v) / len(v) if v else float("nan")
        sh = sum(1 for x in gs if "close" in x["p"] and "post" in x["p"] and x["p"]["close"] - x["p"]["post"] > 0.002)
        lo = sum(1 for x in gs if "close" in x["p"] and "post" in x["p"] and x["p"]["close"] - x["p"]["post"] < -0.002)
        sa = sum(1 for x in gs if "close" in x["p"] and "post" in x["p"]) - sh - lo

        def roi(k):
            v = [pf(x["o"][k], x["won"]) for x in gs if k in x["o"]]
            return sum(v) / len(v) * 100 if v else float("nan")
        say(f"{g:32s} {len(gs):4d} {mv('open', 'post'):+10.2f} {mv('post', '+2h'):+10.2f} {mv('post', 'close'):+11.2f} "
            f"{f'{sh}/{sa}/{lo}':>20s} {roi('ours'):+9.1f} {roi('open'):+9.1f} {roi('+2h'):+8.1f} {roi('close'):+9.1f}")


M = [r for r in rows if r["j"]["market"] == "ml" and "post" in r["p"]]
mltable(M, "A. MONEYLINE UNIT PLAYS - the path (points of no-vig win chance, + = toward our side) and flat ROI at each look")

# the posted price against the tape at the post (is the number we print the number that was there?)
d = [(c.imp(r["o"]["ours"]) - c.imp(r["o"]["post"])) * 100 for r in M]
say("")
say(f"posted price vs the tape's price at the post: same {sum(1 for x in d if abs(x) < 0.05)}, ours better "
    f"{sum(1 for x in d if x <= -0.05)}, ours worse {sum(1 for x in d if x >= 0.05)} (mean {sum(d) / len(d):+.2f} pts of implied)")

# B. open -> post: did the market agree with us before we posted?
say("")
say("B. MARKET AGREEMENT AT THE POST (open -> post, no-vig points on OUR side; a pick only when the tape opened 2h+ before the post)")
say(f"{'group':30s} {'moved AGAINST us 1+':>34s} {'flat (-1..+1)':>34s} {'moved TOWARD us 1+':>34s}")


def agree(rs, name):
    a, f, t = [], [], []
    for r in rs:
        if "open" not in r["p"]:
            continue
        op = r["looks"]["open"]
        if (c.T(r["posted"]) - c.T(op["t"])).total_seconds() < 7200:
            continue
        m = (r["p"]["post"] - r["p"]["open"]) * 100
        (a if m <= -1 else t if m >= 1 else f).append(pf(r["o"]["ours"], r["won"]))
    if len(a) + len(f) + len(t) >= 8:
        say(f"{name:30s} {c.fmt(a):>34s} {c.fmt(f):>34s} {c.fmt(t):>34s}")


agree(M, "ALL moneyline")
for lab in sorted(set(r["lab"] for r in M)):
    agree([r for r in M if r["lab"] == lab], lab)
for lg in sorted(set(r["j"]["league"] for r in M)):
    agree([r for r in M if r["j"]["league"] == lg], "league " + lg)
agree([r for r in M if r["j"]["odds"] > 0], "dogs")
agree([r for r in M if r["j"]["odds"] <= 0], "favorites")
agree([r for r in M if r["j"]["date"] < "2026-11-15"], "first half (to 11/14)")
agree([r for r in M if r["j"]["date"] >= "2026-11-15"], "second half (11/15 on)")

# units-weighted
say("")
say("the same in UNITS (what the bankroll saw):")
for nm, lo, hi in (("against 1+", -99, -1), ("flat", -1, 1), ("toward 1+", 1, 99)):
    u = w = n = 0
    for r in M:
        if "open" not in r["p"] or (c.T(r["posted"]) - c.T(r["looks"]["open"]["t"])).total_seconds() < 7200:
            continue
        m = (r["p"]["post"] - r["p"]["open"]) * 100
        if (m <= -1 and nm.startswith("against")) or (m >= 1 and nm.startswith("toward")) or (-1 < m < 1 and nm == "flat"):
            n += 1
            u += r["j"]["units"]
            w += r["j"]["units"] * pf(r["o"]["ours"], r["won"])
    say(f"  {nm:12s} {n:3d} plays, {w:+.1f}u on {u:.1f}u ({(w / u * 100 if u else 0):+.1f}%)")

# C. post -> close as a result predictor (CLV: is beating the close worth anything on our picks?)
say("")
say("C. AFTER THE POST (post -> close): the picks the market then came to vs ran from (ROI at OUR price)")
for nm, rs in (("ALL", M), ("dogs", [r for r in M if r["j"]["odds"] > 0]), ("favorites", [r for r in M if r["j"]["odds"] <= 0]),
               ("hockey", [r for r in M if r["j"]["league"] == "nhl"]), ("college hoops", [r for r in M if r["j"]["league"] == "ncaab"])):
    a, f, t = [], [], []
    for r in rs:
        if "close" not in r["p"]:
            continue
        m = (r["p"]["close"] - r["p"]["post"]) * 100
        (a if m <= -1 else t if m >= 1 else f).append(pf(r["o"]["ours"], r["won"]))
    say(f"  {nm:14s} ran from us 1+: {c.fmt(a)} | flat: {c.fmt(f)} | came to us 1+: {c.fmt(t)}")

# D. spreads
S = [r for r in rows if r["j"]["market"] == "spread" and "post" in r["ln"]]
say("")
say(f"D. THE SPREAD PLAYS ({len(S)}; college hoops stack play): the number, open -> post -> close (+ = the number got better for a later bettor is NEGATIVE here: we show OUR edge, + = we hold a better number than that look)")


def cover(line, margin):
    v = margin + line
    return 1 if v > 0 else 0 if v < 0 else 0.5


for nm, rs in (("ALL spread plays", S), ("laying points", [r for r in S if r["j"]["line"] < 0]),
               ("getting points", [r for r in S if r["j"]["line"] > 0]),
               ("|number| <= 3", [r for r in S if abs(r["j"]["line"]) <= 3]),
               ("|number| 3.5-9.5", [r for r in S if 3 < abs(r["j"]["line"]) < 10]),
               ("|number| 10+", [r for r in S if abs(r["j"]["line"]) >= 10])):
    if not rs:
        continue
    oc = [r["ln"]["ours"] - r["ln"]["close"] for r in rs if "close" in r["ln"]]
    oo = [r["ln"]["ours"] - r["ln"]["open"] for r in rs if "open" in r["ln"]]
    bt = sum(1 for x in oc if x > 0)
    ws = sum(1 for x in oc if x < 0)
    w = sum(1 for r in rs if r["won"])
    # the same bet at the open's number / the close's number (at -110)
    def at(k):
        v = [cover(r["ln"][k], r["margin"]) for r in rs if k in r["ln"] and r.get("margin") is not None]
        return f"{sum(v):.1f} of {len(v)}" if v else "-"
    say(f"  {nm:18s} {w}-{len(rs) - w}; ours vs open {sum(oo) / max(1, len(oo)):+.2f} pts; ours vs close "
        f"{sum(oc) / max(1, len(oc)):+.2f} pts (beat {bt} / same {len(oc) - bt - ws} / worse {ws}); "
        f"covers at the open's number {at('open')}, ours {at('ours')}, the close's {at('close')}")
say("  by what the number did from the open to the post (toward us = our side got MORE expensive before we bet):")
a, f, t = [], [], []
for r in S:
    if "open" in r["ln"] and (c.T(r["posted"]) - c.T(r["looks"]["open"]["t"])).total_seconds() >= 7200:
        m = r["ln"]["open"] - r["ln"]["post"]      # + = our side lost points since the open = the market came our way
        (t if m >= 0.5 else a if m <= -0.5 else f).append(pf(r["j"]["odds"], r["won"]))
say(f"    market moved AGAINST us 0.5+: {c.fmt(a)} | flat: {c.fmt(f)} | TOWARD us 0.5+: {c.fmt(t)}")
a, f, t = [], [], []
for r in S:
    if "close" in r["ln"]:
        m = r["ln"]["ours"] - r["ln"]["close"]
        (t if m >= 0.5 else a if m <= -0.5 else f).append(pf(r["j"]["odds"], r["won"]))
say(f"    after the post - ran from us 0.5+: {c.fmt(a)} | flat: {c.fmt(f)} | came to us 0.5+: {c.fmt(t)}")
json.dump([{"date": r["j"]["date"], "team": r["j"]["team"], "lab": r["lab"], "market": r["j"]["market"], "units": r["j"]["units"],
            "won": r["won"], "odds": r["o"], "p": r.get("p"), "ln": r.get("ln"), "posted": r["posted"]} for r in rows],
          open(os.path.join(c.HERE, "c1_rows.json"), "w"))
say.save()
