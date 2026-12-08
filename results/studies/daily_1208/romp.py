"""12/8 daily studies - the board check, the South Dakota +160 card's 🧹 line: "won by 10 or more points in 3 of
their last 5 games". The count on every game against the count on Division I games (the tune-ups out), the first-half
line and the covers line as the pool computes them.
python results/studies/daily_1208/romp.py"""
import sys

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402
import sports_breakdown_v24 as v  # noqa: E402

GID = "ncaab:401922034"


def main():
    games = sd.load_games()
    g = games[GID]
    fin = sorted((x for x in games.values() if x["league"] == "ncaab" and x["status"] == "final" and x["start"] < g["start"]),
                 key=lambda x: x["start"])
    v._d1_set(fin)
    for side, lost in (("away", False), ("home", True)):
        tid = g[side]
        s = [x for x in fin if tid in (x["home"], x["away"]) and x["start"] >= "2026-10-01"]
        real = v._form(s, tid, "ncaab")
        print(g[side + "_name"], "games", len(s), "D1 games", len(real), "| not D1:",
              [(x["away_name"] if x["home"] == tid else x["home_name"]) for x in s if x not in real])
        print("   romps (every game):", v.romps(s, tid, "ncaab", lost=lost), " romps (D1 games):", v.romps(real, tid, "ncaab", lost=lost))
        print("   first half, D1 last 5:", v.early_score(real, tid, "ncaab"), " every game:", v.early_score(s, tid, "ncaab"))
        print("   covers last 8:", v.covers(s, tid, 8), " last 10 (every game):", v._last_n(s, tid, 10), " (D1):", v._last_n(real, tid, 10))


if __name__ == "__main__":
    main()
