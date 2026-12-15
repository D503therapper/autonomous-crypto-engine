"""12/15 daily studies - the board check: the Flames +136 2u Dog card said "Sabres played last night" - the Sabres'
last game was a 2 PM Eastern start in Ottawa, 29 hours before this puck drop. The posted card through the page's
check (an OLDER card's words are fixed on the render) and the card written again offline (no network, a copy of the
leg - nothing saved). python results/studies/daily_1215/flames_card.py [team] [day]"""
import copy
import json
import sys

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd           # noqa: E402
import sports_model as sm          # noqa: E402
import sports_breakdown_v24 as bd  # noqa: E402
import sports_card_check as cc     # noqa: E402

TEAM = sys.argv[1] if len(sys.argv) > 1 else "Flames"
DAY = sys.argv[2] if len(sys.argv) > 2 else "2026-12-15"


def main():
    games = sd.load_games()
    model = json.load(open("data/sports/model.json"))
    picks = json.load(open("data/sports/picks.json"))
    pk = next(p for p in picks if p.get("date") == DAY and any(l["team"] == TEAM for l in p["legs"]))
    leg = copy.deepcopy(next(l for l in pk["legs"] if l["team"] == TEAM))
    g = games[leg["game_id"]]
    for side in ("home", "away"):
        prev = sorted((x for x in games.values() if x["league"] == g["league"] and g[side] in (x["home"], x["away"])
                       and x["start"] < g["start"] and x["status"] == "final"), key=lambda x: x["start"])[-1]
        hrs = (bd._t(g["start"]) - bd._t(prev["start"])).total_seconds() / 3600
        print(f"{g[side + '_name']}: last game {prev['start']} (tzo {prev.get('tzo')}, {prev.get('city')}) - {hrs:.0f} hours "
              f"before this one - game_when = {bd.game_when(prev, g)}")
    print("AS POSTED:")
    print("   under the pick:", leg.get("why_line"))
    for x in leg.get("breakdown", []):
        print("   |", x)
    print("THE POSTED CARD THROUGH THE PAGE'S CHECK (where='render'):")
    print("   under the pick:", cc.check_one(pk, copy.deepcopy(leg), leg.get("why_line"), games))
    for x in cc.check(pk, copy.deepcopy(leg), list(leg.get("breakdown") or []), games, why=leg.get("why_line") or ""):
        print("   |", x)
    print("   the goalie line alone (the page shows it once the goalie page confirms him):",
          cc.day_game_said(next((x for x in leg["breakdown"] if x.startswith("🥅")), ""), leg, games))
    elo = sm.ratings(games, model)
    out = bd.breakdown(leg, games, elo, {leg["league"]: {}}, set())
    print("WRITTEN AGAIN (breakdown VERSION", __import__("sports_breakdown").VERSION, "):")
    print("   under the pick:", leg.get("why_line"), "| b2b_when:", leg.get("b2b_when"))
    for x in out:
        print("   |", x)
    print("   fact:", leg.get("fact"))
    print("   facts:", leg.get("facts"))
    print("   spare:", leg.get("spare"))


if __name__ == "__main__":
    main()
