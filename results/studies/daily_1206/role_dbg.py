"""12/5 daily studies - the board check: a team's season, game by game, with each opponent's rating against OUR
rating, its role at the close and whether the opponent is Division I (is a record held against them fair?).
python results/studies/daily_1206/role_dbg.py "<their name>" "<our name>" [league]"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402
import sports_model as sm  # noqa: E402
import sports_breakdown_v24 as bd  # noqa: E402


def main():
    them, us = sys.argv[1], sys.argv[2]
    lg = sys.argv[3] if len(sys.argv) > 3 else "ncaab"
    games = sd.load_games()
    e = sm.ratings(games, json.load(open("data/sports/model.json")))[lg]
    gs = [g for g in games.values() if g.get("league") == lg and g.get("status") == "final" and g["start"] >= "2026-10-15"]
    ids = {}
    for g in gs:
        ids[g["home_name"]] = g["home"]
        ids[g["away_name"]] = g["away"]
    tid, oid = ids[them], ids[us]
    print("our rating", us, round(e.r.get(oid, 1500)), "| their rating", them, round(e.r.get(tid, 1500)))
    for g in sorted(gs, key=lambda x: x["start"]):
        if tid in (g["home"], g["away"]):
            o = g["away"] if g["home"] == tid else g["home"]
            on = g["away_name"] if g["home"] == tid else g["home_name"]
            print(g["start"][:10], "H" if g["home"] == tid else "A", "N" if str(g.get("neutral")) == "1" else " ",
                  bd._line(g, tid)[:12].ljust(12), on.ljust(22), "rated", round(e.r.get(o, 1500)),
                  "ABOVE US" if e.r.get(o, 1500) > e.r.get(oid, 1500) else "", "role", bd.ml_role(g, tid),
                  "non-D1" if bd.non_d1(lg, o) else "")


if __name__ == "__main__":
    main()
