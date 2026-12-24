"""12/24 daily studies - the board check, built again offline:
(1) today's slate (12/24) - every moneyline side with its read against its price, and the Thursday-night NFL pool;
(2) tomorrow's NBA slate (12/25) - the first live night of the second-night hold: who is on a second night, who the
    hold takes off the 8 AM rows, who comes back inside 4 hours of the tip; the same with the 12/23 slate as a control.
python results/studies/daily_1224/board_dry.py"""
import json
import sys
from datetime import datetime, timezone, date, timedelta

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402
import sports  # noqa: E402


def need(o):
    return 100 / (o + 100) if o > 0 else -o / (-o + 100)


def show(c):
    o = c.get("odds") or 0
    return (f"   {c['league']:6s} {c['team']:16s} {o:+5d} vs {str(c.get('opp')):16s} read {c.get('p'):.3f} needs {need(o):.3f} "
            f"mkt {c.get('p_market')} own {c.get('raw_own')} second_night {c.get('second_night')}")


def main():
    games = sd.load_games()
    model = json.load(open("data/sports/model.json"))
    inj = {}
    for lg in ("nba", "nfl", "ncaaf", "ncaab", "nhl"):
        inj[lg] = {t: [] for g in games.values() if g["league"] == lg and g["start"] > "2026-12-01" for t in (g["home"], g["away"])}
    sd.fetch_injuries = lambda lg: inj.get(lg)
    sports.load_states(games)
    print("== 12/24, the 8 AM board (16:00 UTC), no injury lists (the morning's report is not kept)")
    now = datetime(2026, 12, 24, 16, 0, tzinfo=timezone.utc)
    cands = sports.candidates(games, model, now, date(2026, 12, 24), inj)
    for c in cands:
        if c.get("market") == "ml":
            print(show(c), "| beats price" if c.get("p", 0) > need(c.get("odds") or 0) else "| under its price",
                  "| past -150" if (c.get("odds") or 0) < -150 else "")
    for gid in sports.night_games(games, date(2026, 12, 24), [], now):
        pool = [c for c in cands if c.get("game_id") == gid]
        print("   night game", gid, "pool", [(c["team"], c["market"], c["odds"]) for c in pool])
        for c in pool:
            if c["market"] in ("ml", "spread"):
                print(f"      {c['team']} {c['market']} {c['odds']:+d}: good {sports.good(c)} real_value {sports.real_value(c)} "
                      f"tier {sports.leg_tier(c)} hurt {c.get('hurt')} own_beats {sports.own_beats(c) if c['market'] == 'ml' else '-'} "
                      f"fighting {sports.fighting(c)} trap {c.get('trap')} edge {c.get('edge')}")
        print("   night_pick:", (lambda r: r and [(x["team"], x["odds"]) for x in r["legs"]])(sports.night_pick(pool)))
    for d, hh in (("2026-12-25", 16), ("2026-12-23", 16)):
        y, m_, dd = map(int, d.split("-"))
        now = datetime(y, m_, dd, hh, 0, tzinfo=timezone.utc)
        keep = sports.NBA_2ND_NIGHT_HOLD_FROM
        if d < keep:
            sports.NBA_2ND_NIGHT_HOLD_FROM = d
        for g in games.values():   # a past slate: its games put back to "not started" (the control)
            if g["league"] == "nba" and g["start"] >= now.strftime("%Y-%m-%dT%H:%M") and g.get("status") != "pre":
                g["status"] = "pre"
        cands = sports.candidates(games, model, now, date(y, m_, dd), inj)
        nba = [c for c in cands if c.get("league") == "nba" and c.get("market") == "ml"]
        print(f"\n== {d} NBA, the 8 AM board - the second-night hold (switch {sports.NBA_2ND_NIGHT_HOLD_FROM})")
        for c in nba:
            print(show(c))
        m = {}
        said = []
        kept = sports.second_night_hold(cands, now, m, say=said.append)
        for s in said:
            print("  ", s)
        gone = [c["team"] for c in cands if c not in kept]
        print("   held off the 8 AM rows:", gone, "| memory:", sorted(m.get("second_night_seen") or {}))
        # every held dog comes back 4 hours before ITS tip, carrying its morning price; and not a minute before
        for c in cands:
            if c in kept:
                continue
            t = sports._start(c)
            early = sports.second_night_hold(cands, t - timedelta(hours=4, minutes=5), dict(m), say=None)
            back = sports.second_night_hold(cands, t - timedelta(hours=3, minutes=55), dict(m), say=None)
            b = [x for x in back if x.get("game_id") == c.get("game_id") and x.get("side") == c.get("side") and x.get("market") == "ml"]
            e = [x for x in early if x.get("game_id") == c.get("game_id") and x.get("side") == c.get("side") and x.get("market") == "ml"]
            print(f"   {c['team']}: 4h05 before the tip on the rows {bool(e)} | 3h55 before {bool(b)} | "
                  f"morning price kept {b[0].get('held_2nd') if b else None}")
            assert not e and b
        # nothing but a second-night NBA moneyline dog is ever taken
        for c in cands:
            if c not in kept:
                assert c["league"] == "nba" and c.get("market", "ml") == "ml" and c["odds"] >= 100 and c.get("second_night")
        sports.NBA_2ND_NIGHT_HOLD_FROM = keep


if __name__ == "__main__":
    main()
