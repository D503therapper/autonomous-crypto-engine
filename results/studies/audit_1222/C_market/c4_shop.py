"""C4 - BOOK SHOPPING / THE SECOND SOURCE.
(a) LIVE: every leg since 11/23 with a second look stamped at the post (price_2nd - Action Network's consensus): our posted
    price against it, in cents of payout and points of implied chance, and whether the gap says anything about the result.
(b) THE PAID HISTORY (NHL 2021-23, NBA 2020-23 moneylines; the last snapshot before the game - the morning look): what the
    board's own feed book (DraftKings) pays against the middle of the US books and against the best of them, on the sides the
    engine bets (dogs +100..+350, favorites -150..-101). No results needed: the gain is the fair win chance x the extra payout.
    Settled before (not re-run): shopping football spreads gets back half the juice (11/11); the stale / outlier book is dead.
python results/studies/audit_1222/C_market/c4_shop.py"""
import gzip
import json
import os
import statistics
from collections import defaultdict

import clib as c

say = c.Out("c4_shop.out")
P = json.load(open(os.path.join(c.DATA, "picks.json")))
rows = []
for p in P:
    if p.get("lean") or len(p["legs"]) != 1:
        continue
    l = p["legs"][0]
    x = l.get("price_2nd") or {}
    if x.get("odds") is None or l.get("odds") is None:
        continue
    if l.get("market") == "spread" and x.get("line") is not None and float(x["line"]) != float(l.get("line")):
        continue
    res = l.get("result") or p.get("status")
    rows.append(dict(date=p["date"], lg=l["league"], mkt=l["market"], ours=l["odds"], two=x["odds"], ok=x.get("ok"),
                     won=(res == "won") if res in ("won", "lost") else None, units=p.get("units") or (p.get("stake") or 0) / 100))
say(f"(a) legs with a second-source price at the post: {len(rows)} ({min(r['date'] for r in rows)} .. {max(r['date'] for r in rows)})")


def cents(a, b):
    """payout cents on a $1 bet: ours minus theirs"""
    return (c.dec(a) - c.dec(b)) * 100


for nm, rs in (("ALL", rows), ("moneyline", [r for r in rows if r["mkt"] == "ml"]), ("spread (same number)", [r for r in rows if r["mkt"] == "spread"]),
               ("ml dogs", [r for r in rows if r["mkt"] == "ml" and r["ours"] > 0]),
               ("ml favorites", [r for r in rows if r["mkt"] == "ml" and r["ours"] < 0]),
               ("nhl", [r for r in rows if r["lg"] == "nhl"]), ("nba", [r for r in rows if r["lg"] == "nba"]),
               ("ncaab ml", [r for r in rows if r["lg"] == "ncaab" and r["mkt"] == "ml"])):
    if not rs:
        continue
    d = [cents(r["ours"], r["two"]) for r in rs]
    ip = [(c.imp(r["two"]) - c.imp(r["ours"])) * 100 for r in rs]
    say(f"  {nm:22s} n {len(rs):3d}: ours pays {sum(d) / len(d):+.1f} cents on the dollar vs the consensus (median {statistics.median(d):+.1f}); "
        f"ours better {sum(1 for x in d if x > 0.5)} / same {sum(1 for x in d if abs(x) <= 0.5)} / worse {sum(1 for x in d if x < -0.5)}; "
        f"{sum(ip) / len(ip):+.2f} pts of implied chance")
g = [r for r in rows if r["won"] is not None]
say("  does the gap say anything? (graded legs, ROI at our price)")
for nm, fn in (("ours 1+ pt better than the consensus", lambda v: v >= 1), ("inside a point", lambda v: -1 < v < 1),
               ("ours 1+ pt worse", lambda v: v <= -1)):
    rs = [r for r in g if fn((c.imp(r["two"]) - c.imp(r["ours"])) * 100)]
    say(f"    {nm:38s} {c.fmt([(c.dec(r['ours']) - 1) if r['won'] else -1.0 for r in rs])}")

US = ("draftkings", "fanduel", "betmgm", "caesars", "williamhill_us", "betrivers", "pointsbetus", "espnbet", "barstool", "wynnbet",
      "sugarhouse", "twinspires", "foxbet", "unibet_us", "superbook")
say("")
say("(b) THE PAID HISTORY - the feed book (DraftKings) against the US books, the last snapshot before each game")
for lg, f in (("nhl", "icehockey_nhl"), ("nba", "basketball_nba")):
    last = {}
    for ln in gzip.open(os.path.join(c.DATA, "odds_history", f + ".jsonl.gz"), "rt"):
        r = json.loads(ln)
        if "b" not in r or r["snap"] >= r["t"]:
            continue
        if (c.T(r["t"]) - c.T(r["snap"])).total_seconds() > 14 * 3600:
            continue
        if r["id"] not in last or r["snap"] > last[r["id"]]["snap"]:
            last[r["id"]] = r
    cells = defaultdict(list)
    nb = []
    for r in last.values():
        b = {k: v for k, v in r["b"].items() if k in US and v and v[0] and v[1] and (v[0] < 0 or v[1] < 0)}
        if "draftkings" not in b or len(b) < 4:
            continue
        nb.append(len(b))
        for i in (0, 1):
            ds = sorted(c.dec(v[i]) for v in b.values())
            med = statistics.median(ds)
            pm = statistics.median([c.novig(v[i], v[1 - i]) for v in b.values()])
            dk = c.dec(b["draftkings"][i])
            # throw out a book more than 12% off the middle (a bad row, not a price)
            ds = [x for x in ds if abs(x / med - 1) <= 0.12]
            best = max(ds)
            second = sorted(ds)[-2] if len(ds) > 1 else best
            am = (med - 1) * 100 if med >= 2 else -100 / (med - 1)
            band = "dog +100..+199" if 100 <= am <= 199 else "dog +200..+350" if 200 <= am <= 350 else \
                "fav -150..-101" if -150 <= am <= -101 else None
            if not band:
                continue
            cells[band].append((pm * (dk - med), pm * (best - dk), pm * (second - dk), pm * (best - med), (best - dk) * 100,
                                dk >= best - 1e-9, c.hold(*b["draftkings"])))
    say(f"  {lg}: {len(last)} games with a game-day snapshot, {len(nb)} with DraftKings + 3 more US books (median {statistics.median(nb):.0f} books)")
    for band in ("dog +100..+199", "dog +200..+350", "fav -150..-101"):
        v = cells[band]
        if not v:
            continue
        n = len(v)
        say(f"    {band:16s} n {n:5d}: DraftKings vs the middle {sum(x[0] for x in v) / n * 100:+.2f}% of ROI | the best US book over "
            f"DraftKings {sum(x[1] for x in v) / n * 100:+.2f}% ({sum(x[4] for x in v) / n:.1f} cents) | the 2nd best over DraftKings "
            f"{sum(x[2] for x in v) / n * 100:+.2f}% | DraftKings IS the best {sum(1 for x in v if x[5]) / n * 100:.0f}% of the time | "
            f"DraftKings' two-way juice {sum(x[6] for x in v) / n * 100:.2f}%")
say.save()
