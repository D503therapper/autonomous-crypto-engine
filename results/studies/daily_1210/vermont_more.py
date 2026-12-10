"""12/10 daily studies - the board check: the facts the Vermont +4.5 card did NOT say, and which rule kept each off.
Merrimack's home record (1-2), its record as the favorite (4-3), and the ratings behind the Oakland-class guards.
python results/studies/daily_1210/vermont_more.py"""
import json
import sys

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd           # noqa: E402
import sports_model as sm          # noqa: E402
import sports_breakdown_v24 as bd  # noqa: E402

GID = "ncaab:401920697"


def main():
    games = sd.load_games()
    model = json.load(open("data/sports/model.json"))
    elo = sm.ratings(games, model)
    g = games[GID]
    tid, oid = g["away"], g["home"]
    e = elo["ncaab"] if isinstance(elo, dict) else elo
    fin = [x for x in games.values() if x["league"] == "ncaab" and x["status"] == "final" and x["start"] < g["start"]
           and x["start"] >= "2026-07-01"]
    theirs = sorted([x for x in fin if oid in (x["home"], x["away"])], key=lambda x: x["start"])
    ours = sorted([x for x in fin if tid in (x["home"], x["away"])], key=lambda x: x["start"])
    rate = lambda t: round(e.r[t]) if t in e.r else None   # noqa: E731
    print("ratings: Vermont", rate(tid), "| Merrimack", rate(oid))
    for x in theirs:
        o = bd._opp_id(x, oid)
        home = x["home"] == oid
        print("  Merrimack", x["start"][:10], "N" if str(x.get("neutral") or "0") == "1" else "H" if home else "A",
              x["away_name"] if home else x["home_name"], x["home_score"], x["away_score"], "| opp rating", rate(o),
              "| tougher than Vermont:", bd._tougher(x, oid, tid, e), "| ml", x.get("ml_home" if home else "ml_away"))
    print("site_unfair (their home record, against us):", bd.site_unfair(theirs, oid, tid, "home", e, "ncaab"))
    print("their record as the favorite:", bd.role_record(theirs, oid, "fav"), "| as the dog:", bd.role_record(theirs, oid, "dog"))
    print("our record as the dog:", bd.role_record(ours, tid, "dog"), "| our covers, last 8:", bd.covers(ours, tid, 8),
          "| theirs:", bd.covers(theirs, oid, 8))
    print("our streak:", bd._streak(ours, tid), "| close games ours:", bd.close_games(ours, tid, "ncaab"),
          "| theirs:", bd.close_games(theirs, oid, "ncaab"))
    print("our top scorer (14+ a night over the last 5):", bd.top_scorer("ncaab", tid, g["start"]),
          "| men in double figures:", bd.double_figures("ncaab", tid, g["start"], []))


if __name__ == "__main__":
    main()
