"""12/27 - THE BREAKDOWN TRUTH SWEEP, part 3: today's live cards as the page shows them, before and after one pass of
the fixed watch (sports.fresh_card_facts) - a DRY RUN on a copy: no request goes out (the game-day read is off, so the
pass only applies what the leg already holds), nothing is written.     python results/studies/truth_1227/live.py"""
import copy
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
os.chdir(ROOT)
import sports                             # noqa: E402
import sports_data as sd                  # noqa: E402
import sports_card_check as cc            # noqa: E402
import sports_gameday as gd               # noqa: E402
import sports_verify as sv                # noqa: E402
import card_audit as ca                   # noqa: E402

DAY = sys.argv[1] if len(sys.argv) > 1 else "2026-12-27"


def show(pk, leg, games):
    wl, lines = ca.shown(pk, leg, games)
    print("   under the pick:", wl)
    for t, men, q in cc.out_chips(leg, games):
        if men or q:
            print(f"   🚑 {t} out: {', '.join(men)}" + (f" · ❓ {q}" if q else ""))
    for x in lines:
        print("   ", x)


def main():
    gd.ON[0] = False
    picks = json.load(open("data/sports/picks.json"))
    games = sd.load_games()
    for pk in picks:
        if pk.get("date") != DAY:
            continue
        for leg in pk["legs"]:
            g = games.get(leg["game_id"]) or {}
            print(f"\n=== {leg['team']} {leg.get('odds')} ({pk['kind']}) - game {g.get('status')} - AS THE PAGE SHOWS IT NOW")
            show(pk, leg, games)
            new = copy.deepcopy(leg)
            sports.fresh_card_facts(games, [new], {})
            changed = {k: (leg.get(k), new.get(k)) for k in ("stale", "fresh", "gameday", "facts_at") if leg.get(k) != new.get(k)}
            print(f"--- AFTER ONE PASS OF THE FIXED WATCH (what moved: {json.dumps(changed, ensure_ascii=False)})")
            show({**pk, "legs": [new]}, new, games)
            print("--- the hourly who-plays check on it:", sv.wrong_words(pk, new, g, None) or "nothing wrong")


if __name__ == "__main__":
    main()
