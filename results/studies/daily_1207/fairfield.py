"""12/7 daily studies - yesterday's Fairfield +230 2u (posted the morning after the brawl): who played at Merrimack
against who had been playing (the roster box scores - minutes a man, this game and his season before it).
python results/studies/daily_1207/fairfield.py"""
import json
import sys

sys.path.insert(0, ".")
import sports_roster as sr     # noqa: E402

GID = "ncaab:401924766"


def main():
    import os
    labs = sorted(f[len("ncaab_"):-7] for f in os.listdir(sr.DIR) if f.startswith("ncaab_") and f.endswith(".csv.gz"))
    rows = sr.load("ncaab", seasons=labs[-1:])
    game = [r for r in rows if r["gid"] == GID]
    teams = sorted({r["team"] for r in game})
    print("rows in the game:", len(game), "teams", teams)
    for t in teams:
        mine = [r for r in rows if r["team"] == t and r["start"] < game[0]["start"]]
        gids = sorted({(r["start"], r["gid"]) for r in mine})
        tot = {}
        for r in mine:
            try:
                st = json.loads(r.get("stats") or "{}")
            except ValueError:
                continue
            m = float(st.get("minutes") or 0)
            if m > 0:
                d = tot.setdefault(r["player"], [0, 0.0, 0.0])
                d[0] += 1
                d[1] += m
                d[2] += float(st.get("points") or 0)
        now = {}
        for r in game:
            if r["team"] == t:
                st = json.loads(r.get("stats") or "{}")
                now[r["player"]] = (float(st.get("minutes") or 0), float(st.get("points") or 0))
        print(f"== team {t}: {len(gids)} games before")
        for p, (n, m, pts) in sorted(tot.items(), key=lambda x: -x[1][1])[:11]:
            g = now.get(p)
            print(f"   {p:24s} {n:2d} games {m / n:5.1f} min {pts / n:5.1f} pts | this game: "
                  + (f"{g[0]:.0f} min {g[1]:.0f} pts" if g and g[0] > 0 else "DID NOT PLAY"))


if __name__ == "__main__":
    main()
