"""12/14 daily studies - the board check: the Charleston -1.5 card posted with 4 fact lines (the floor is 6). What do the
files hold for Charleston against Belmont? Both teams' games, D1 box profiles, schedules, what each pool's bars saw.
python results/studies/daily_1214/charleston.py"""
import json
import sys

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd           # noqa: E402
import sports_model as sm          # noqa: E402
import sports_breakdown_v24 as bd  # noqa: E402
import sports_card_sell as cs      # noqa: E402

US, THEM, TID, OID, GID = "Charleston", "Belmont", "232", None, "ncaab:401920764"


def main():
    games = sd.load_games()
    model = json.load(open("data/sports/model.json"))
    lg = "ncaab"
    gl = sorted((x for x in games.values() if x["league"] == lg), key=lambda x: x["start"])
    g = games[GID]
    oid = g["home"]
    e = sm.ratings(games, model)
    allfin = [x for x in gl if x["status"] == "final"]
    bd._D1["key"], bd._D1["set"] = None, sm.ncaab_d1(allfin)
    fin = [x for x in allfin if "2026-10-01" <= x["start"] < g["start"]]
    r = e[lg].r if isinstance(e, dict) else e.r
    for nm, t in ((US, TID), (THEM, oid)):
        print("==", nm, "rating", round(r.get(t, 0)))
        mine = [x for x in fin if t in (x["home"], x["away"])]
        for x in mine:
            h = x["home"] == t
            o = x["away"] if h else x["home"]
            print("   ", x["start"][:10], "N" if x.get("neutral") == "1" else ("H" if h else "A"), x["away_name"] if h else x["home_name"],
                  (x["home_score"], x["away_score"]) if h else (x["away_score"], x["home_score"]),
                  "nonD1" if bd.non_d1(lg, o) else round(r.get(o, 0)), "spread_home", x.get("spread_home"), "ml", x.get("ml_home") if h else x.get("ml_away"))
        real = bd._real(mine, t, lg)
        print("   schedule (D1):", cs.sched(real, t, e[lg] if isinstance(e, dict) else e))
        p = cs.profile(lg, real, t)
        if p:
            n = p["n"]
            print("   D1 box games", n, "| per game: pf %.1f pa %.1f reb margin %.1f  to %.1f  forced %.1f  fg%% %s  opp fg%% %s  3p%% %s  opp 3p%% %s  fta %.1f  o_fta %.1f" % (
                p["pf"] / n, p["pa"] / n, (p["reb"] - p["o_reb"]) / n, p["to"] / n, p["o_to"] / n, cs.pct(p, "fgm", "fga"), cs.pct(p, "o_fgm", "o_fga"),
                cs.pct(p, "tpm", "tpa"), cs.pct(p, "o_tpm", "o_tpa"), p["fta"] / n, p["o_fta"] / n))
            print("      ", {k: round(p[k] / n, 1) for k in ("paint", "o_paint", "fast", "o_fast", "ast", "stl") if p.get(k) is not None})


if __name__ == "__main__":
    bd.non_d1  # noqa: B018
    main()
