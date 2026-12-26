"""12/26 daily studies - the board check, built again offline off the files as they stand:
every moneyline dog today with its read, its price, its dog score and what keeps it off; the hockey Dog of the Day
the 13:38 UTC preview had (Lightning +105 2u) and why it did not post; the NBA second-night hold.
python results/studies/daily_1226/board_dry.py [HH:MM utc]"""
import json
import sys
from datetime import datetime, timezone, date

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402
import sports  # noqa: E402


def need(o):
    return 100 / (o + 100) if o > 0 else -o / (-o + 100)


def main():
    hh, mm = (sys.argv[1] if len(sys.argv) > 1 else "16:00").split(":")
    games = sd.load_games()
    model = json.load(open("data/sports/model.json"))
    sports.load_states(games)
    now = datetime(2026, 12, 26, int(hh), int(mm), tzinfo=timezone.utc)
    inj = {}
    for lg in ("nba", "nfl", "ncaaf", "ncaab", "nhl"):
        try:
            inj[lg] = sd.fetch_injuries(lg)
        except Exception as e:  # offline: no report
            inj[lg] = None
            print("   no injury read offline for", lg, repr(e)[:80])
    cands = sports.candidates(games, model, now, date(2026, 12, 26), inj)
    print(f"== 12/26 at {hh}:{mm} UTC: {len(cands)} rows")
    for c in sorted(cands, key=lambda c: (c["league"], c["team"])):
        if c.get("market") != "ml" or (c.get("odds") or 0) < 100:
            continue
        print(f"   {c['league']:6s} {c['team']:16s} {c['odds']:+5d} vs {str(c.get('opp')):16s} read {c.get('p'):.3f} needs "
              f"{need(c['odds']):.3f} own {c.get('raw_own')} score {c.get('dog_score')} hurt {c.get('hurt')} "
              f"wait {c.get('waiting')} 2nd {c.get('second_night')} reasons {str(c.get('reasons'))[:160]}")


if __name__ == "__main__":
    main()
