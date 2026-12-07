"""12/7 daily studies - the board check: the game-file facts behind today's four cards (each team's season games,
home / road records, last 3 scoring) and the Cowboys game's key-player edge as the engine reads it now.
python results/studies/daily_1207/card_facts.py"""
import json
import sys

sys.path.insert(0, ".")
import sports_data as sd          # noqa: E402
import sports_players as sp       # noqa: E402

GIDS = ("nfl:401873108", "nhl:401892878", "nba:401937106", "nhl:401892877")


def season(games, lg, tid, before):
    y, m = int(before[:4]), int(before[5:7])
    lo = f"{y if m >= 7 else y - 1}-07-01"
    out = []
    for g in games.values():
        if g["league"] != lg or g["status"] != "final" or not lo <= g["start"] < before:
            continue
        if str(g.get("stype") or "2") != "2" or tid not in (g["home"], g["away"]):
            continue
        home = g["home"] == tid
        try:
            us, them = (float(g["home_score"]), float(g["away_score"])) if home else (float(g["away_score"]), float(g["home_score"]))
        except (KeyError, TypeError, ValueError):
            continue
        out.append((g["start"][:10], "H" if home else "A", g["away_name"] if home else g["home_name"], int(us), int(them)))
    return sorted(out)


def main():
    games = sd.load_games()
    for gid in GIDS:
        g = games[gid]
        print("=====", gid, g["away_name"], "@", g["home_name"], g["start"], g["status"])
        for side in ("away", "home"):
            ss = season(games, g["league"], g[side], g["start"])
            w = sum(a > b for *_, a, b in ss)
            hw = sum(a > b for _, s, _, a, b in ss if s == "H")
            hn = sum(s == "H" for _, s, *_ in ss)
            rw = sum(a > b for _, s, _, a, b in ss if s == "A")
            n = len(ss)
            print(f"  {g[side + '_name']}: {w}-{n - w}, home {hw}-{hn - hw}, road {rw}-{n - hn - rw}, "
                  f"for {sum(x[3] for x in ss) / max(n, 1):.1f} against {sum(x[4] for x in ss) / max(n, 1):.1f}; "
                  f"last 3 for {sum(x[3] for x in ss[-3:]) / 3:.1f} against {sum(x[4] for x in ss[-3:]) / 3:.1f}")
            print("    last 6:", ss[-6:])
    sp.CACHE = sp.load()
    ke = sp.key_edges({k: games[k] for k in GIDS[:1]}, sp.CACHE)
    print("key edge (home minus away), the Cowboys game:", ke)
    c = json.load(open("data/sports/qb_calls.json")).get(GIDS[0])
    print("the call:", {s: (v.get("called"), v.get("how")) for s, v in (c or {}).items()})


if __name__ == "__main__":
    main()
