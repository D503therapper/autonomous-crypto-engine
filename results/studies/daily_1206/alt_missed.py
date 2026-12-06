"""12/6 daily studies - the altitude over's universe THIS season (a true home floor 1,400 m+, a closing total), game
by game: bet or not, the over's price, both teams' scoring read against the number - which of the rule's games did
the early box not post, and how did they go?  Facts, not a study.  python results/studies/daily_1206/alt_missed.py"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402
import sports_early as se  # noqa: E402
import sports_model as sm  # noqa: E402


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def main():
    games = sd.load_games("ncaab")
    e = json.load(open("data/sports/early.json"))
    bet = {p["game_id"]: p for p in e["picks"] if p.get("spot") == "alt_over"}
    tally = {}
    for g in sorted(games.values(), key=lambda x: x["start"]):
        if g["start"] < "2026-11-01" or g.get("status") != "final":
            continue
        if str(g.get("neutral") or "0") in ("1", "True", "true") or (sm._num(g.get("elev")) or 0) < se.ALT_HI_M:
            continue
        tot, hs, as_ = num(g.get("total")), num(g.get("home_score")), num(g.get("away_score"))
        if hs is None:
            continue
        p = bet.get(g["id"])
        if tot is None:
            k = "no closing total"
        elif p:
            k = "BET"
        elif not se.alt_1111(g):
            k = "before the 11/12 rule"
        else:
            k = "NOT BET"
        res = "-" if tot is None else ("over" if hs + as_ > tot else "under" if hs + as_ < tot else "push")
        t = tally.setdefault(k, [0, 0])
        t[0] += res == "over"
        t[1] += res in ("over", "under")
        print(f"{g['start'][:16]} {g['away_name'][:16]:<16} @ {g['home_name'][:14]:<14} {g.get('elev'):>5} m  close {tot} "
              f"({g.get('over_odds')}) pts {hs + as_:.0f} {res:<5} {k}" + (f" at {p['line']} read {p.get('read')}" if p else ""))
    for k, t in tally.items():
        print(f"  {k}: the over at the close {t[0]}-{t[1] - t[0]}")


if __name__ == "__main__":
    main()
