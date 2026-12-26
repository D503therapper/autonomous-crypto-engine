"""12/26 daily studies S2 - A MAN THE 8 AM REPORT HAD "OUT" WHO PLAYED (a read of our own cards, not a bet): the Rams
+166 of 12/25 named "the Seahawks gotta play without RB Zach Charbonnet" - ESPN's feed alone had him and CB Josh Jobe
out at 8 AM, both were ACTIVE at the kick (the game-day check said so on the card, and the price ran 5 cents against
us when the inactives came out). The 11/23 accuracy audit read the cards of 11/2-11/23 (134 of 138 "out" right) before
the game-day check existed; this reads every posted leg since that carries the game-day word (leg["gameday"]):
each man the card had OUT at the post against what game day said, by league and by how many sources had him out.
python results/studies/daily_1226/s2_out_then_played.py"""
import json
from collections import Counter


def main():
    picks = json.load(open("data/sports/picks.json"))
    n = Counter()
    bad = []
    for pk in picks:
        for leg in pk.get("legs") or []:
            gd = leg.get("gameday") or {}
            if not gd:
                continue
            lg = (leg.get("game_id") or ":").split(":")[0]
            src = leg.get("inj_src") or {}
            for side, key in (("ours", "outs"), ("theirs", "opp_outs")):
                for m in leg.get(key) or []:
                    name = m.split(" (")[0]
                    word = gd.get(name)
                    if word is None:
                        continue
                    played = word in ("active", "playing", "played", "in")
                    k = (lg, "one source" if len(src.get(name) or []) <= 1 else "two+ sources")
                    n[k + ("played" if played else "sat",)] += 1
                    if played:
                        bad.append((pk["date"], leg.get("team"), side, m, word, src.get(name), leg.get("reasons")))
    print("men a posted card had OUT at the post, with a game-day word on file:")
    for k in sorted({x[:2] for x in n}):
        s, p = n[k + ("sat",)], n[k + ("played",)]
        print(f"   {k[0]:6s} {k[1]:12s} sat {s:3d} | PLAYED {p:3d}")
    print("\nthe men who played:")
    for b in bad:
        print("  ", b[0], b[1], "|", b[2], b[3], "->", b[4], "| sources", b[5])
        print("        the leg's reasons:", [r[:90] for r in (b[6] or [])])


if __name__ == "__main__":
    main()
