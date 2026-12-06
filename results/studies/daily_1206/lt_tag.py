"""12/4 daily studies - one tracker tag in full: the record at its judge size (the first N graded, by day), all of
it, by month, and the rows.  python results/studies/daily_1206/lt_tag.py "<tag start>" [N]"""
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import sports_data as sd  # noqa: E402
import sports_leads as sl  # noqa: E402


def dec(o):
    return 1 + (o / 100 if o > 0 else 100 / -o)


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
        if hs == as_ or r.get("market") == "spread":
            continue
        rows.append((g["start"], (hs > as_) == (r["side"] == "home"), r.get("odds") or 100,
                     g["home_name"] if r["side"] == "home" else g["away_name"]))
    rows.sort()

    def line(name, rs):
        w = sum(x[1] for x in rs)
        pr = sum((dec(o) - 1) if won else -1 for _, won, o, _ in rs)
        exp = sum(1 / dec(o) for _, _, o, _ in rs)
        print(f"  {name:28s} {w}-{len(rs) - w}  {pr:+.1f}u  {pr / max(1, len(rs)) * 100:+.1f}% on {len(rs)}  (the prices expected {exp:.1f} wins with the vig in)")
    line(f"the first {n} graded", rows[:n])
    line("all", rows)
    by = defaultdict(list)
    for x in rows:
        by[x[0][:7]].append(x)
    for m in sorted(by):
        line(m, by[m])
    for x in rows[-12:]:
        print("     ", x[0][:10], x[3], x[2], "W" if x[1] else "L")


if __name__ == "__main__":
    main()
