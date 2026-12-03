"""12/3 daily studies - the board check: which of a hockey team's last 10 box scores a man is in (the "played lately"
window the 2+ out no-units rule reads) and what the rule answers at a given hour.
python results/studies/daily_1203/played_dbg.py nhl "Red Wings" 2026-12-04T00:00Z "William Wallinder" "Mason Appleton"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402
import sports_absences as sa  # noqa: E402


def main():
    lg, team, before = sys.argv[1], sys.argv[2], sys.argv[3]
    men = sys.argv[4:]
    games = sd.load_games(lg)
    tid = next(g[s] for g in games.values() for s in ("home", "away") if g[s + "_name"] == team)
    real = [(s, gid, rs) for s, gid, rs in sa._games(lg).get(str(tid), [])
            if s < before and str((games.get(gid) or {}).get("stype") or "2") in sd.REAL]
    last = real[-sa.PLAYED_WINDOW[lg]:]
    print(team, tid, "box games on file:", len(real), "- the window:")
    for s, gid, rs in last:
        names = {sa._nm(r["player"]) for r in rs}
        print("  ", s, gid, len(names), "men", {m: sa.match(m, names) for m in men})
    reg = sa.regulars(games, lg, tid, before)
    print("regulars:", reg and len(reg), {m: bool(reg and sa.match(m, reg)) for m in men})
    fin = sorted(g["start"] for g in games.values() if tid in (g["home"], g["away"]) and g.get("status") == "final")
    print("last finals on the schedule:", fin[-4:])


if __name__ == "__main__":
    main()
