"""12/4 daily studies - which tracker tags crossed a round judge size (30 / 40 / 50 / 60 / 75 / 100 ...) since the
last read: today's graded count against the count among rows logged before a day, and every line of sports_leads.py /
sports.py that names the tag with the word "judge".
python results/studies/daily_1208/lt_crossed.py [since-day]"""
import os
import re
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import sports_data as sd  # noqa: E402
import sports_leads as sl  # noqa: E402

SINCE = sys.argv[1] if len(sys.argv) > 1 else "2026-12-03"
MARKS = (20, 25, 30, 40, 50, 60, 75, 100, 150, 200)


def dec(o):
    return 1 + (o / 100 if o > 0 else 100 / -o)


def main():
    games = {}
    for lg in ("nfl", "ncaaf", "nhl", "nba", "ncaab", "mlb"):
        games.update(sd.load_games(lg))
    by = defaultdict(list)
    for r in sl.load():
        g = games.get(r["game_id"]) or {}
        if g.get("status") != "final":
            continue
        try:
            hs, as_ = float(g["home_score"]), float(g["away_score"])
        except (KeyError, TypeError, ValueError):
            continue
        if r.get("market") == "spread":
            try:
                m = (hs - as_ if r["side"] == "home" else as_ - hs) + float(r["line"])
            except (KeyError, TypeError, ValueError):
                continue
            if m == 0:
                continue
            won, o = m > 0, -110
        elif hs == as_:
            continue
        else:
            won, o = (hs > as_) == (r["side"] == "home"), r.get("odds") or 100
        for t in r["tags"]:
            if sl.counts(t, r.get("odds")):
                by[t].append((r["day"], won, o))
    src = open("sports_leads.py").read() + open("sports.py").read() + open("CLAUDE.md").read()
    for t, rs in sorted(by.items(), key=lambda kv: -len(kv[1])):
        n, old = len(rs), sum(1 for d, _, _ in rs if d < SINCE)
        hit = [m for m in MARKS if old < m <= n]
        if not hit:
            continue
        w = sum(x[1] for x in rs)
        pr = sum((dec(o) - 1) if won else -1 for _, won, o in rs)
        print(f"CROSSED {hit}: {t}  {w}-{n - w} {pr:+.1f}u {pr / n * 100:+.1f}% on {n} (was {old})")
        i = src.find(t[:60])
        if i >= 0:
            ctx = src[max(0, i - 500):i + 900]
            for m in re.finditer(r"[^.;]*judge[^.;]*", ctx, re.I):
                print("      ..." + " ".join(m.group(0).split())[:300])


if __name__ == "__main__":
    main()
