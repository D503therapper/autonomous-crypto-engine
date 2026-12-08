"""12/8 daily studies - the board check: a Pacific day's slate by league (the pro games listed), the altitude over's
venue, and what the run log said about the sides it held or passed.
python results/studies/daily_1208/slate.py [day]"""
import json
import sys
from collections import Counter
from datetime import datetime, timedelta

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402

D = sys.argv[1] if len(sys.argv) > 1 else "2026-12-08"


def main():
    games = sd.load_games()
    lo = datetime.strptime(D, "%Y-%m-%d") + timedelta(hours=8)
    hi = lo + timedelta(hours=24)
    day = [g for g in games.values() if g.get("start") and lo <= datetime.strptime(g["start"][:16], "%Y-%m-%dT%H:%M") < hi]
    print("games by league:", dict(Counter(g["league"] for g in day)))
    for g in sorted(day, key=lambda x: x["start"]):
        if g["league"] in ("nba", "nhl", "nfl"):
            print("  ", g["league"], g["start"], g["away_name"], g.get("ml_away"), "@", g["home_name"], g.get("ml_home"), "open", g.get("ml_away_open"),
                  g.get("ml_home_open"), "inj", g.get("inj_away"), g.get("inj_home"), g["status"], "stype", g.get("stype"))
    g = games.get("ncaab:401922234")
    if g:
        print("the over's game:", g["away_name"], "@", g["home_name"], "elev m", g.get("elev"), "neutral", g.get("neutral"), "total", g.get("total"),
              "over", g.get("over_odds"), "stype", g.get("stype"), g.get("city"), g.get("state"))
    m = json.load(open("data/sports/model.json"))
    print("model keys:", [k for k in m if any(w in k for w in ("hold", "board", "best", "max"))])
    print("hold_seen:", json.dumps(m.get("hold_seen"), ensure_ascii=False)[:1500])
    h = json.load(open("data/sports/health.json"))
    print("health problems:", json.dumps(h.get("problems") or h.get("issues") or [], ensure_ascii=False)[:800], "| keys", list(h.keys())[:12])
    lm = json.load(open("data/sports/lock_miss.json"))
    print("lock_miss:", json.dumps(lm, ensure_ascii=False)[:700])


if __name__ == "__main__":
    main()
