"""12/20 daily studies (the 12/16 reader) - the board check: the Marshall -141 card said "Last 5: 4-1" with a tune-up in it. The card is
written again offline (no network, a copy of the leg - nothing saved) with every fact pool traced: what each pool
offered, what the write-up kept, what the card check took off and why.
python results/studies/daily_1222/card_rebuild.py [team] [day]"""
import copy
import json
import sys

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd           # noqa: E402
import sports_model as sm          # noqa: E402
import sports_breakdown_v24 as bd  # noqa: E402
import sports_card_sell as cs      # noqa: E402
import sports_card_check as cc     # noqa: E402

TEAM = sys.argv[1] if len(sys.argv) > 1 else "SC Upstate"
DAY = sys.argv[2] if len(sys.argv) > 2 else "2026-12-12"


def trace(mod, name):
    f = getattr(mod, name)

    def w(*a, **k):
        r = f(*a, **k)
        print(f"--- {mod.__name__}.{name} offered:")
        for x in (r if isinstance(r, (list, tuple)) else [r]):
            print("      ", json.dumps(x, ensure_ascii=False, default=str)[:260])
        return r
    setattr(mod, name, w)


def main():
    games = sd.load_games()
    model = json.load(open("data/sports/model.json"))
    picks = json.load(open("data/sports/picks.json"))
    leg = next(copy.deepcopy(l) for p in picks if p.get("date") == DAY for l in p["legs"] if l["team"] == TEAM)
    print("AS POSTED:")
    for x in leg.get("breakdown", []):
        print("   |", x)
    for n in ("fill_facts", "deep_facts", "matchup_facts"):
        trace(bd, n)
    for n in ("sell_facts", "case_edges", "sched_lines"):
        if hasattr(cs, n):
            trace(cs, n)
    for n in ("refill",):
        if hasattr(cc, n):
            trace(cc, n)
    elo = sm.ratings(games, model)
    inj = {leg["league"]: {}}      # no network: the card is written off the files alone
    out = bd.breakdown(leg, games, elo, inj, set())
    print("REBUILT:")
    for x in out:
        print("   |", x)
    print("under the pick:", leg.get("why_line") or leg.get("why"), "| sold:", leg.get("sold"))
    print("spare:", leg.get("spare"))
    print("bd_tags:", leg.get("bd_tags"))


if __name__ == "__main__":
    main()
