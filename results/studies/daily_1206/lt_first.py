"""12/5 daily studies - one tracker tag at its judge size, spread tags included: the first N graded (by game start),
all of them, by month.  python results/studies/daily_1206/lt_first.py "<tag start>" [N]"""
import os
import sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import sports_data as sd  # noqa: E402
import sports_leads as sl  # noqa: E402


def main():
    want, n = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 50
    games = {}
    for lg in ("nfl", "ncaaf", "nhl", "nba", "ncaab", "mlb"):
        games.update(sd.load_games(lg))
    rows = []
    for r in sl.load():
        g = games.get(r["game_id"]) or {}
        if g.get("status") != "final" or not any(t.startswith(want) and sl.counts(t, r.get("odds")) for t in r["tags"]):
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
            won, dec = m > 0, 1 + 100 / 110
        elif hs == as_:
            continue
        else:
            o = r.get("odds") or 100
            won, dec = (hs > as_) == (r["side"] == "home"), 1 + (o / 100 if o > 0 else 100 / -o)
        rows.append((g["start"], won, dec))
    rows.sort()

    def line(name, rs):
        if rs:
            w = sum(x[1] for x in rs)
            pr = sum(d - 1 if won else -1 for _, won, d in rs)
            ex = sum(1 / d for _, _, d in rs)
            print(f"  {name:<22} {w}-{len(rs) - w}  {100 * w / len(rs):.1f}% won  {pr:+.1f}u  {100 * pr / len(rs):+.1f}% on {len(rs)}"
                  f"  (the prices expected {ex:.1f} wins with the vig in)")
    line(f"the first {n} graded", rows[:n])
    line("all", rows)
    by = defaultdict(list)
    for x in rows:
        by[x[0][:7]].append(x)
    for k in sorted(by):
        line(k, by[k])


if __name__ == "__main__":
    main()
