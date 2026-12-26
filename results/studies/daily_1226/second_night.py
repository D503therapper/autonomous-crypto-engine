"""12/26 daily studies - the 🗓️ NBA second-night hold on today's slate (12/26) and tomorrow's (12/27), off the files
as they stand, no injury lists: who is on a second night, who the hold takes off the 8 AM rows.
python results/studies/daily_1226/second_night.py"""
import json
import sys
from datetime import datetime, timezone, date

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402
import sports  # noqa: E402


def main():
    games = sd.load_games()
    model = json.load(open("data/sports/model.json"))
    inj = {lg: {t: [] for g in games.values() if g["league"] == lg and g["start"] > "2026-12-01" for t in (g["home"], g["away"])}
           for lg in ("nba", "nfl", "ncaaf", "ncaab", "nhl")}
    sd.fetch_injuries = lambda lg: inj.get(lg)
    sports.load_states(games)
    print("switch:", sports.NBA_2ND_NIGHT_HOLD_FROM)
    for d in ((2026, 12, 26), (2026, 12, 27)):
        now = datetime(*d, 16, 0, tzinfo=timezone.utc)
        for g in games.values():
            if g["league"] == "nba" and g["start"] >= now.strftime("%Y-%m-%dT%H:%M") and g.get("status") != "pre":
                g["status"] = "pre"
        cands = sports.candidates(games, model, now, date(*d), inj)
        nba = [c for c in cands if c.get("league") == "nba" and c.get("market") == "ml"]
        print(f"\n== {date(*d)} NBA, the 8 AM rows: {len(nba)} moneyline sides")
        for c in nba:
            print(f"   {c['team']:14s} {c['odds']:+5d} vs {c['opp']:14s} second night {c.get('second_night')}")
        said = []
        kept = sports.second_night_hold(cands, now, {}, say=said.append)
        for s in said:
            print("  ", s)
        print("   held off the 8 AM rows:", [c["team"] for c in cands if c not in kept])


if __name__ == "__main__":
    main()
