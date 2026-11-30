"""11/30 weekly review - THE RE-LISTED GAME, WHICH LISTING HAS THE PRICE ON THE RIGHT TEAM? For the six re-listed games
whose price stayed in its slot (relist.out), what the engine's own ratings (nothing to do with ESPN's listing) say about
each team, off the replay rows: the ratings read (elo_p / raw_own) and the no-vig price as the FINAL file has it. If
the final file had the prices on the wrong teams the "dog" would read far over its price on the ratings in every game.
Usage: python results/studies/weekly_1130/relist2.py >> results/studies/weekly_1130/relist.out"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dogs_1117"))
import dlib as D  # noqa: E402

G = ["ncaab:401920528", "ncaab:401921674", "ncaab:401921673", "ncaab:401917547", "ncaab:401918972", "ncaab:401911523"]
R = [r for r in D.r3() if r["gid"] in G]
print("\n==== what the engine's own ratings say (the final file's listing):")
for g in G:
    for r in sorted([r for r in R if r["gid"] == g], key=lambda r: r["odds"]):
        print(f"  {g} {str(r['team'])[:14]:14s} {r['odds']:+5d} no-vig {r.get('p_market')} | elo_p {r.get('elo_p')} raw_own {r.get('raw_own')} own_p {r.get('own_p')} "
              f"p {r.get('p')} | dog_read {r.get('dog_read')} | {r['result']}")
