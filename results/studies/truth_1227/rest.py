"""12/27 - THE BREAKDOWN TRUTH SWEEP, part 2: the rest / back-to-back words. Every posted card since 12/1 whose lines
say "played last night" / a back-to-back / the second night / rest, against the clock in the game files (hours from each
team's last start to this start). No request goes out.     python results/studies/truth_1227/rest.py"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import sports_data as sd                  # noqa: E402
import sports_card_check as cc            # noqa: E402

B2B = re.compile(r"last night|back-to-back|second night|second leg|played yesterday|yesterday afternoon|right back at it|"
                 r"tired legs|no rest|\brested\b|night off|days? off|days? of rest|fewer days|more days", re.I)


def main():
    picks = json.load(open("data/sports/picks.json"))
    games = sd.load_games()
    n = bad = 0
    for pk in picks:
        if (pk.get("date") or "") < "2026-12-01":
            continue
        for leg in pk.get("legs") or []:
            lines = [x for x in [leg.get("why_line") or ""] + list(leg.get("breakdown") or []) if isinstance(x, str) and B2B.search(x)]
            if not lines:
                continue
            us, th = cc.team_facts(games, leg, "us") or {}, cc.team_facts(games, leg, "them") or {}
            hu, ht = us.get("hours"), th.get("hours")
            n += 1
            flag = ""
            if any(re.search(r"last night|back-to-back|second night|yesterday|right back at it", x, re.I) for x in lines):
                tired_them = ht is not None and ht <= 29
                tired_us = hu is not None and hu <= 36
                if not tired_them and not (hu is not None and hu <= 29):
                    flag = "NOBODY on a back-to-back by the clock"
                elif tired_them and tired_us:
                    flag = "WE played inside 36 hours too"
            bad += bool(flag)
            print(f"{pk['date']} {leg['league']} {leg.get('team')} vs {leg.get('opp')} | hours us {hu and round(hu)} them {ht and round(ht)} | {flag}")
            for x in lines:
                print("     ", x[:230])
    print(n, "cards with rest words;", bad, "flagged")


if __name__ == "__main__":
    main()
