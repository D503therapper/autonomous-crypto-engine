"""12/23 daily studies - the board check: the 🌙 night-before spread stack post, DRY-RUN offline (no network, a temp
early file, nothing saved) on a chosen game day: sports_early.stack_night at 8:23 PM PT the night before, with the
files as they stand, the games of the game day put back to "not started". Prints the candidates in the pool, what the
night post takes / leaves and why, each row, the early box markup and the game-day box.
python results/studies/daily_1223/night_dry.py 2026-12-24            (tonight's real run)
python results/studies/daily_1223/night_dry.py 2026-12-23 force      (a past day: the switch date moved back)"""
import html
import json
import os
import sys
import tempfile
from datetime import datetime, timezone, timedelta, date

sys.path.insert(0, ".")
import sports_http as sh  # noqa: E402
sh.ON[0] = False
import sports_verify  # noqa: E402
sports_verify.ON[0] = False
import sports  # noqa: E402
import sports_early as se  # noqa: E402
import sports_data as sd  # noqa: E402

DAY = sys.argv[1] if len(sys.argv) > 1 else "2026-12-24"
FORCE = len(sys.argv) > 2


def main():
    se.PATH = os.path.join(tempfile.mkdtemp(), "early.json")
    games = sd.load_games()
    model = json.load(open(os.path.join(sd.DATA, "model.json")))
    d = date.fromisoformat(DAY)
    now = datetime(d.year, d.month, d.day, 4, 23, tzinfo=timezone.utc)     # 8:23 PM PT the night before
    cut = now.strftime("%Y-%m-%dT%H:%MZ")
    sd.fetch_injuries = lambda lg: {t: [] for g in games.values() if g["league"] == lg and g["start"] > "2026-12-01"
                                    for t in (g["home"], g["away"])}
    if FORCE:
        se.STACK_NIGHT_FROM = DAY
        sports.DECIDE_1223_FROM = min(sports.DECIDE_1223_FROM or DAY, DAY) if hasattr(sports, "DECIDE_1223_FROM") else None
    for g in games.values():
        if g["start"] >= cut and g.get("status") != "pre":
            g["status"] = "pre"
            g["home_score"] = g["away_score"] = ""
            g["ls_home"] = g["ls_away"] = ""
    n_day = [g for g in games.values() if g["league"] == "ncaab" and se._t(g["start"]).astimezone(se.PT).date() == d]
    print(f"game day {DAY}: {len(n_day)} college hoops games on file | the switch: STACK_NIGHT_FROM {se.STACK_NIGHT_FROM} | "
          f"the cap: {sports.ncaab_stack_play_cap(DAY)} | now {now:%Y-%m-%d %H:%M} UTC")
    _c = sports.candidates

    def cc(*a, **k):
        r = _c(*a, **k)
        sp_ = [c for c in r if c.get("market") == "spread" and c.get("league") == "ncaab"]
        ok = [c for c in sp_ if sports.ncaab_stack_play_ok(c)]
        print(f"candidates {len(r)} | college hoops spread sides {len(sp_)} | pass the stack play's own check {len(ok)}")
        for c in ok:
            g = games.get(c["game_id"]) or {}
            print(f"    pool: {c['team']} {c['line']:+g} ({c['odds']}) stack {c.get('spread_stack')} on {c.get('spread_stack_n')} "
                  f"| waiting {c.get('waiting')} hurt {c.get('hurt')} | played the night before: "
                  f"{se.played_night_before(games, g, d)}")
        return r
    sports.candidates = cc
    st = {"picks": []}
    board = os.path.join(tempfile.mkdtemp(), "none.json")
    out = se.stack_night(games, model, {}, st, now, {}, board)
    print("ROWS POSTED:", len(out))
    for r in out:
        print(json.dumps({k: v for k, v in r.items() if k != "bd_tags"}, ensure_ascii=False))
        g = games[r["game_id"]]
        assert not se.played_night_before(games, g, d), "a team that played the night before"
        assert r["units"] in (0.5, 1.0) and (r["units"] == 1.0) == bool(r["stack_1u"]), r
    assert len({r["game_id"] for r in out}) == len(out), "a game twice"
    st["picks"] = out
    again = se.stack_night(games, model, {}, st, now + timedelta(hours=1), {}, board)
    print("A SECOND RUN THE SAME NIGHT ADDS:", len(again), "(must be 0)")
    assert not again
    se.ON = True
    print("--- the early box (the night of the post) ---")
    print(se.html({"picks": out}, html.escape, now=now, games=games)[:2500])
    print("--- the 🎯 box on game day, 9 AM PT ---")
    print(se.gameday_html({"picks": out}, games, html.escape, now=now + timedelta(hours=12, minutes=37), day=DAY)[:1800])
    # the 8 AM board must not double a night row: the board's own stack plays with the early rows' games taken
    cands = _c(games, model, now + timedelta(hours=11, minutes=37), d, {"ncaab": sd.fetch_injuries("ncaab")})
    taken = {r["game_id"] for r in out}
    board8 = sports.ncaab_stack_plays([c for c in cands if not c.get("hurt") and not c.get("waiting")], set(taken))
    print("the 8 AM board's stack plays with the night rows' games taken:", [(c["team"], c["line"]) for c in board8])
    assert not {c["game_id"] for c in board8} & taken
    n8 = se.stack_night_8am(st, games, now + timedelta(hours=11, minutes=37))
    print("rows stamped with the 8 AM number:", n8, se.stack_night_record(st))


if __name__ == "__main__":
    main()
