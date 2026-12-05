"""OUTSIDE EVIDENCE - somebody else's REAL table tennis bet log (public repo andydiaz122/cpr-table-tennis-website,
commit 5bd4618e: a model betting Czech Liga Pro at two US-facing books, 2/26 - 4/19/2026). Not our data, not our
model - read only to see what a serious attempt at this exact market returned, at what prices and stakes, and how it
ended (data/telemetry.json: the books limited the accounts).

    python3 outside_log.py <clone>"""
import json
import math
import sys
from collections import defaultdict

D = sys.argv[1]
rows = json.load(open(D + "/data/bets_snapshot.json"))
rows = [r for r in rows if r.get("is_win") in (True, False) and r.get("odds_at_bet") and r.get("stake_amount")]
print("%d settled bets, %s -> %s" % (len(rows), min(r["match_date"] for r in rows)[:10], max(r["match_date"] for r in rows)[:10]))


def line(name, R):
    n = len(R)
    w = sum(1 for r in R if r["is_win"])
    st = sum(r["stake_amount"] for r in R)
    pnl = sum(r["profit_loss"] for r in R)
    be = sum(1 / r["odds_at_bet"] for r in R)                      # wins needed to break even at these prices
    var = sum((1 / r["odds_at_bet"]) * (1 - 1 / r["odds_at_bet"]) for r in R)
    flat = sum((r["odds_at_bet"] - 1) if r["is_win"] else -1 for r in R) / n
    print("%-14s %4d bets  %d-%d  break-even %.1f wins (z %+.2f)  staked $%.0f  P&L $%+.0f  ROI %+.1f%% on the money, %+.1f%% a flat bet  avg price %.2f  avg stake $%.0f  biggest $%.0f"
          % (name, n, w, n - w, be, (w - be) / math.sqrt(var), st, pnl, 100 * pnl / st, 100 * flat,
             sum(r["odds_at_bet"] for r in R) / n, st / n, max(r["stake_amount"] for r in R)))


line("all", rows)
by = defaultdict(list)
for r in rows:
    by[r.get("bookmaker") or "?"].append(r)
for k, v in by.items():
    line(k, v)
rows.sort(key=lambda r: r["match_date"])
line("first half", rows[: len(rows) // 2])
line("second half", rows[len(rows) // 2:])
wk = defaultdict(list)
for r in rows:
    wk[r["match_date"][:7]].append(r)
for k in sorted(wk):
    line(k, wk[k])
print("the log's own last word:", json.load(open(D + "/data/telemetry.json")).get("summary"))
