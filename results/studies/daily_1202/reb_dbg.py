"""12/2 daily studies - the 🧲 "rebounds a night over the last 4" line: each team's last box games, the opponent, whether
it is a Division I school, and the team's rebounds that night.  python results/studies/daily_1202/reb_dbg.py 160 108"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import sports_data as sd  # noqa: E402
import sports_absences as sa  # noqa: E402
import sports_breakdown_v24 as bd  # noqa: E402


def main():
    games = sd.load_games("ncaab")
    before = sys.argv[-1] if sys.argv[-1].startswith("20") else "2026-12-02T20:00Z"
    for tid in [a for a in sys.argv[1:] if not a.startswith("20")]:
        rows = sa._real(None, "ncaab", tid, before)
        print("team", tid, "box games", len(rows))
        for s, gid, rs in rows[-7:]:
            g = games.get(gid, {})
            opp = g.get("away") if g.get("home") == tid else g.get("home")
            oname = g.get("away_name") if g.get("home") == tid else g.get("home_name")
            reb = sum(bd._box_stat(json.loads(r.get("stats") or "{}"), "rebounds") or 0 for r in rs)
            print("  ", s[:10], oname, "NON-D1" if bd.non_d1("ncaab", opp) else "", "rebounds", reb)
        for n in (4,):
            print("   box_avg last", n, bd.box_avg("ncaab", tid, before, "rebounds", n))


if __name__ == "__main__":
    main()
