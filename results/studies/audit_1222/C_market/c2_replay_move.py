"""C2 (replay) - THE ENGINE vs THE MOVE on the board today's code builds (the 11/30 + 12/17 funnel rows on this machine:
every candidate 2023-10 .. 2026-12-15 with its replay pick kind, the close and ESPN's open). The live table (c1, B) said
our picks the market had moved AGAINST before the post lost and the ones it had come TO won. The replay bets the close, so
"open -> close moved against / toward the side we then bet AT THE CLOSE" is the same question with no look-ahead (the move is
finished when the bet is made). Football is left out of the pooled line (its stored open is the summer look-ahead number).
Halves: A = seasons 2023-24 + 2024-25, B = 2025-26 + this season.
python results/studies/audit_1222/C_market/c2_replay_move.py"""
import glob
import json
import os
import random
from collections import defaultdict

import clib as c

say = c.Out("c2_replay_move.out")
rows, seen = [], set()
for f in sorted(glob.glob(os.path.expanduser("~/.cache/d503_dogs1117/rows/f?0.jsonl"))) + \
        [os.path.expanduser("~/.cache/d503_dogs1217/fE0.jsonl")]:
    for ln in open(f):
        r = json.loads(ln)
        k = (r["gid"], r["side"], r["market"])
        if k in seen or r.get("result") not in ("won", "lost") or r["market"] != "ml":
            continue
        seen.add(k)
        try:
            h, a, ho, ao = float(r["ml_home"]), float(r["ml_away"]), float(r["ml_home_open"]), float(r["ml_away_open"])
        except Exception:
            continue
        if not (h and a and ho and ao):
            continue
        me = r["side"] == "home"
        pc = c.novig(h, a) if me else c.novig(a, h)
        po = c.novig(ho, ao) if me else c.novig(ao, ho)
        r["mv"] = (pc - po) * 100
        r["won"] = r["result"] == "won"
        r["pf"] = (r["dec"] - 1) if r["won"] else -1.0
        s = int(r["date"][:4]) + (1 if r["date"][5:7] >= "07" else 0)
        r["s"] = s
        r["h"] = "A" if s <= 2025 else "B"
        rows.append(r)
say(f"moneyline candidates with an open and a close: {len(rows)}; replay picks among them: {sum(1 for r in rows if r.get('kind'))}")
say(f"dates {min(r['date'] for r in rows)} .. {max(r['date'] for r in rows)}")


def bk(m, w=1.0):
    return "against" if m <= -w else "toward" if m >= w else "flat"


def line(rs, w=1.0):
    g = defaultdict(list)
    for r in rs:
        g[bk(r["mv"], w)].append(r["pf"])
    return " | ".join(f"{k}: {c.fmt(g[k])}" for k in ("against", "flat", "toward"))


def perm(rs, w=1.0, n=2000):
    """how often does a random relabel of the move give a toward-minus-against gap as big"""
    a = [r["pf"] for r in rs if bk(r["mv"], w) == "against"]
    t = [r["pf"] for r in rs if bk(r["mv"], w) == "toward"]
    if len(a) < 10 or len(t) < 10:
        return None
    real = sum(t) / len(t) - sum(a) / len(a)
    pool = a + t
    rnd = random.Random(7)
    hit = 0
    for _ in range(n):
        rnd.shuffle(pool)
        x, y = pool[:len(a)], pool[len(a):]
        if sum(y) / len(y) - sum(x) / len(x) >= real:
            hit += 1
    return real, hit


P = [r for r in rows if r.get("kind")]
say("")
say("A. THE REPLAY'S PICKS by what the price did open -> close on the side it bet (1+ no-vig point)")
groups = [("ALL picks, no football", [r for r in P if r["league"] not in ("nfl", "ncaaf")]),
          ("football picks (stale open)", [r for r in P if r["league"] in ("nfl", "ncaaf")])]
for lg in ("nhl", "nba", "ncaab"):
    groups.append((f"{lg} picks", [r for r in P if r["league"] == lg]))
    groups.append((f"{lg} dogs", [r for r in P if r["league"] == lg and r["odds"] > 0]))
    groups.append((f"{lg} favorites", [r for r in P if r["league"] == lg and r["odds"] <= 0]))
for k in sorted(set(r["kind"] for r in P)):
    groups.append((f"kind {k}", [r for r in P if r["kind"] == k and r["league"] not in ("nfl", "ncaaf")]))
for nm, rs in groups:
    if len(rs) < 30:
        continue
    say(f"{nm:28s} {line(rs)}")
    for h in "AB":
        say(f"{'   half ' + h:28s} {line([r for r in rs if r['h'] == h])}")
    pm = perm(rs)
    if pm:
        say(f"{'':28s} toward minus against {pm[0] * 100:+.1f} pts of ROI; a random relabel as big {pm[1]} of 2,000")

say("")
say("B. THE SAME AT 2+ POINTS")
for nm, rs in groups:
    if len(rs) < 60:
        continue
    say(f"{nm:28s} {line(rs, 2.0)}")

say("")
say("C. THE CONTROL - EVERY candidate dog +100..+350 (picked or not), by the move (the built -4 drift weight's ground)")
for lg in ("nhl", "nba", "ncaab"):
    rs = [r for r in rows if r["league"] == lg and 100 <= r["odds"] <= 350]
    say(f"{lg:6s} {line(rs)}")
    for h in "AB":
        say(f"   {h}   {line([r for r in rs if r['h'] == h])}")
say("")
say("D. every candidate small favorite -150..-101, by the move")
for lg in ("nhl", "nba", "ncaab"):
    rs = [r for r in rows if r["league"] == lg and -150 <= r["odds"] <= -101]
    say(f"{lg:6s} {line(rs)}")
    for h in "AB":
        say(f"   {h}   {line([r for r in rs if r['h'] == h])}")
say.save()
