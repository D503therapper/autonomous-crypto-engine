"""12/8 daily studies - the premature tied "final" at its source: ESPN's scoreboard event as the 02:59 UTC read of
12/8 had it (completed, 2-2, the shootout already in the line scores) through sports_data.parse_scoreboard.
python results/studies/daily_1208/tied_parse.py"""
import sys

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402


def ev(hs, as_, lh, la, completed=True, stype=2, date="2026-12-08T00:00Z"):
    return {"events": [{"id": "1", "date": date, "season": {"type": stype}, "competitions": [{
        "status": {"type": {"completed": completed, "state": "post" if completed else "in"}},
        "competitors": [{"homeAway": "home", "team": {"id": "20", "shortDisplayName": "Lightning"}, "score": str(hs),
                         "linescores": [{"value": x} for x in lh]},
                        {"homeAway": "away", "team": {"id": "29", "shortDisplayName": "Blue Jackets"}, "score": str(as_),
                         "linescores": [{"value": x} for x in la]}]}]}]}


def main():
    for what, lg, a in (("the 02:59 read: completed, 2-2, the shootout in the line scores", "nhl", (2, 2, [0, 0, 2, 0, 0], [1, 1, 0, 0, 1])),
                        ("completed at the end of regulation, nothing after", "nhl", (2, 2, [0, 0, 2], [1, 1, 0])),
                        ("the real final", "nhl", (2, 3, [0, 0, 2, 0, 0], [1, 1, 0, 0, 1])),
                        ("an NFL tie (a real result)", "nfl", (20, 20, [10, 10, 0, 0, 0], [10, 10, 0, 0, 0]))):
        del sd.TIED_FINALS[:]
        g = sd.parse_scoreboard(lg, ev(*a))[0]
        print(f"{what}: status {g['status']}, {g['away_name']} {g['away_score']} @ {g['home_name']} {g['home_score']}, "
              f"lines {g['ls_away']} / {g['ls_home']}, said {sd.TIED_FINALS}")
    keep = sd.TIE_SRC_FROM
    sd.TIE_SRC_FROM = None
    g = sd.parse_scoreboard("nhl", ev(2, 2, [0, 0, 2, 0, 0], [1, 1, 0, 0, 1]))[0]
    print(f"switch off (as it ran on 12/7): status {g['status']}, {g['away_score']}-{g['home_score']}")
    sd.TIE_SRC_FROM = keep


if __name__ == "__main__":
    main()
