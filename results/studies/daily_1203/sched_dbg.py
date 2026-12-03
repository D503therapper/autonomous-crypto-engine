"""12/3 daily studies - the board check: a team's season, game by game, with each opponent's rating beside OUR
team's (the SCHEDULE_FAIR question - which of their losses came to teams rated above us).
python results/studies/daily_1203/sched_dbg.py ncaab "N Dakota St" "UC Davis" [before-day]"""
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
    lg, them, us = sys.argv[1], sys.argv[2], sys.argv[3]
    before = sys.argv[4] if len(sys.argv) > 4 else "2026-12-04"
    games = sd.load_games()
    e = sm.ratings(games, json.load(open("data/sports/model.json")))
    gs = [g for g in games.values() if g["league"] == lg and "2026-10-01" <= (g.get("start") or "") < before]
    ids = {}
    for g in gs:
        for s in ("home", "away"):
            ids.setdefault(g[s + "_name"], g[s])
    tid, oid = ids[them], ids[us]
    el = e.get(lg) if isinstance(e, dict) else e
    print(us, "rating", round(el.r.get(oid, 1500)), "|", them, round(el.r.get(tid, 1500)))
    for g in sorted(gs, key=lambda x: x["start"]):
        if tid not in (g["home"], g["away"]) or g.get("home_score") is None:
            continue
        o = g["away"] if g["home"] == tid else g["home"]
        on = g["away_name"] if g["home"] == tid else g["home_name"]
        print("  ", g["start"][:10], "H" if g["home"] == tid else "A", bd._line(g, tid), on, round(el.r.get(o, 1500)),
              "ABOVE US" if el.r.get(o, 1500) > el.r.get(oid, 1500) else "",
              "non-D1" if bd.non_d1(lg, o) else "", "neutral" if g.get("neutral") else "")


if __name__ == "__main__":
    main()
