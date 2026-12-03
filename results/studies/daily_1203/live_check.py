"""12/3 daily studies - the wired read on tonight's files: how long sports_resume's walk takes, how many of tonight's
college hoops sides it reads and which carry the resume (the weight itself moves nothing before January), and the
NBA home teams that lost their last 3 at home.  python results/studies/daily_1203/live_check.py [day]"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402
import sports_resume as sr  # noqa: E402


def main():
    day = sys.argv[1] if len(sys.argv) > 1 else "2026-12-04"
    games = sd.load_games()
    t = time.time()
    w = sr._walk(games)
    print(f"the walk: {time.time() - t:.1f}s, {len(w[0]) if w else 0} rated teams")
    read = res = 0
    for g in games.values():
        if g.get("status") == "final" or (g.get("start") or "")[:10] != day:
            continue
        if g["league"] == "ncaab":
            for a, b in ((g["home"], g["away"]), (g["away"], g["home"])):
                x = sr.read(games, a, b, g["start"])
                if x is not None:
                    read += 1
                    if x["resume"]:
                        res += 1
                        print("   the resume:", g["home_name"] if a == g["home"] else g["away_name"], "vs",
                              g["away_name"] if a == g["home"] else g["home_name"], x)
        if g["league"] == "nba":
            print("   NBA", g["away_name"], "@", g["home_name"], "- the home team lost its last 3 at home:", sr.home_lost3(games, "nba", g))
    print(f"college sides read: {read}, with the resume: {res}")


if __name__ == "__main__":
    main()
