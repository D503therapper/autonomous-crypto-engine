"""12/27 - THE PROFIT OVERHAUL, the injury leak: every man a posted card listed OUT (ours / theirs) since 10/25
against the game's own box score (sports_card_check.played - he is in the box = he played), by league and by whose
side he was on, with how many sources had him and whether the leg's reasons leaned on the other side's injuries.
Read only.   python results/studies/overhaul_1227/o3_out_played.py > results/studies/overhaul_1227/o3_out_played.out"""
import json
import os
import sys
from collections import Counter
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402
import sports_card_check as cc  # noqa: E402

games = {}
for lg in ("nhl", "nba", "ncaab", "nfl", "ncaaf"):
    games.update(sd.load_games(lg))
n = Counter()
bad = []
lean = Counter()
for pk in json.load(open("data/sports/picks.json")):
    if pk.get("date", "") < "2026-10-25" or len(pk.get("legs") or []) != 1 or not pk.get("units") or pk.get("status") not in ("won", "lost"):
        continue
    leg = pk["legs"][0]
    lg = leg.get("league")
    g = games.get(leg.get("game_id")) or {}
    if g.get("status") != "final":
        continue
    src = leg.get("inj_src") or {}
    leaned = any("opponent missing key" in str(r) or "banged-up" in str(r) for r in leg.get("reasons") or [])
    any_played = False
    for side, key in (("ours", "outs"), ("theirs", "opp_outs")):
        for m in leg.get(key) or []:
            name = m.split(" (")[0]
            box = None
            for s_ in ("home", "away"):
                try:
                    if cc.box_played(lg, g.get("id"), g[s_]):
                        box = True
                except Exception:
                    pass
            if not box:
                n[(lg, side, "no box")] += 1
                continue
            p = cc.played(leg, name, games)
            ns = len(src.get(name) or [])
            n[(lg, side, "PLAYED" if p else "sat")] += 1
            n[(lg, side, ("1 source" if ns <= 1 else "2+ sources") + (" PLAYED" if p else " sat"))] += 1
            if p:
                bad.append((pk["date"], lg, leg.get("team"), side, m, src.get(name), pk["status"], pk["units"]))
                if side == "theirs":
                    any_played = True
    if leg.get("opp_outs"):
        lean[(lg, "a man listed out for THEM played" if any_played else "their outs all sat / no box", pk["status"])] += 1
        if leaned:
            lean[(lg, "the leg's reasons leaned on their injuries", pk["status"])] += 1
print("men a posted card listed OUT at the post against the box score (10/25 on):")
for lg in ("nfl", "ncaaf", "nba", "nhl", "ncaab"):
    for side in ("ours", "theirs"):
        s, p, nb = n[(lg, side, "sat")], n[(lg, side, "PLAYED")], n[(lg, side, "no box")]
        if s + p + nb:
            print(f"   {lg:6s} {side:6s} sat {s:3d} | PLAYED {p:3d} ({100 * p / max(1, s + p):.0f}%) | no box {nb:3d}"
                  f" | one source: sat {n[(lg, side, '1 source sat')]} played {n[(lg, side, '1 source PLAYED')]}"
                  f" | 2+ sources: sat {n[(lg, side, '2+ sources sat')]} played {n[(lg, side, '2+ sources PLAYED')]}")
print("\nthe picks with men out across, by what happened to them:")
for k in sorted(lean):
    print("  ", k, lean[k])
print("\nthe men who played:")
for b in bad:
    print("  ", *b)
