"""12/6 daily studies - yesterday's two lost gap plays: what the efficiency read held for a game (each team's offense /
defense / games counted, the prior it started the season from, the margin and the win chance), and each game the
team played with the opponent's rating - is the read standing on real games?
python results/studies/daily_1206/eff_dbg.py ncaab:401929041"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_cbb_eff as ce  # noqa: E402
import sports_data as sd  # noqa: E402


def main():
    games = sd.load_games("ncaab")
    for gid in sys.argv[1:]:
        g = games[gid]
        f = ce.ratings(games, g["start"])
        pr = ce.predict(games, g)
        print(g["away_name"], "@", g["home_name"], g["start"], "->", {k: round(v, 3) for k, v in pr.items() if isinstance(v, float)})
        prev, po, pd, pt = f["prior"]
        names = {}
        for x in games.values():
            names[str(x.get("home"))] = x.get("home_name")
            names[str(x.get("away"))] = x.get("away_name")
        for side in ("home", "away"):
            t = str(g[side])
            o, d, tt = ce._team(f, t)
            pv = (prev or {}).get("teams", {}).get(t)
            print(f"  {g[side + '_name']}: O {o:+.1f} D {d:+.1f} sum {o + d:+.1f} tempo {tt:+.1f} games {f['n'].get(t)}"
                  f" | prior O {po.get(t, 0):+.1f} D {pd.get(t, 0):+.1f} sum {po.get(t, 0) + pd.get(t, 0):+.1f}"
                  f" | last season's finish {pv and tuple(round(v, 1) for v in pv)}")
            for r in ce._finals(games):
                if r["season"] == ce.season_of(g["start"]) and t in (r["home"], r["away"]) and r["start"] < g["start"]:
                    o_ = r["away"] if r["home"] == t else r["home"]
                    oo, od, _ = ce._team(f, o_)
                    my, th = (r["hs"], r["as_"]) if r["home"] == t else (r["as_"], r["hs"])
                    print(f"      {r['start'][:10]} {'H' if r['home'] == t else 'A'}{' N' if r['neutral'] else ''} {my:.0f}-{th:.0f}"
                          f" {names.get(o_)} (O+D {oo + od:+.1f}, games {f['n'].get(o_)})")


if __name__ == "__main__":
    main()
