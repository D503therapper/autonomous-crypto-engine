"""12/2 daily studies - yesterday's picks: each leg, its game row (the score by halves), the line tape from the post to
the tip (the close), the journal row and the review.  python results/studies/daily_1202/yday4.py 2026-12-01"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import sports_data as sd  # noqa: E402

DAY = sys.argv[1]
SHOW = ("team", "opp", "side", "market", "line", "odds", "p", "p_market", "raw_own", "dog_read", "dog_read_parts",
        "spread_stack", "reasons", "ncaab_fired", "eff_p", "start", "result", "why_line", "review", "stack_parts",
        "spread_reasons", "home", "neutral")


def main():
    games = sd.load_games("ncaab")
    tape = {}
    for fn in ("2026-11.jsonl", "2026-12.jsonl"):
        for ln in open("data/sports/line_history/" + fn):
            r = json.loads(ln)
            tape.setdefault(r["g"], []).append(r)
    jr = json.load(open("data/sports/pick_journal.json"))
    jrows = jr if isinstance(jr, list) else jr.get("rows") or jr.get("picks") or []
    for pk in json.load(open("data/sports/picks.json")):
        if pk.get("date") != DAY:
            continue
        leg = pk["legs"][0]
        print("\n###", leg["team"], pk.get("units"), pk.get("status"), pk.get("pnl"),
              {k: pk[k] for k in pk if k in ("best", "stack_play", "ncaab_play", "posted")})
        for k in SHOW:
            if leg.get(k) not in (None, "", [], {}):
                print("  ", k, "=", json.dumps(leg[k], ensure_ascii=False)[:700])
        g = games.get(leg["game_id"], {})
        print("  GAME", {k: g.get(k) for k in ("home_name", "away_name", "home_score", "away_score", "ls_home", "ls_away",
                                              "ml_home", "ml_away", "ml_home_open", "ml_away_open", "spread_home",
                                              "spread_home_odds", "spread_away_odds", "odds_time", "city", "elev", "tzo")})
        rows = tape.get(leg["game_id"], [])
        keep = rows[:2] + [r for r in rows if "T15:5" <= r["t"][10:] <= "T16:1"][:2] + rows[-3:]
        for r in keep:
            print("  TAPE", r)
        for r in jrows:
            if isinstance(r, dict) and r.get("date") == DAY and r.get("team") == leg["team"]:
                print("  JOURNAL", {k: v for k, v in r.items() if "clos" in k or "beat" in k or k in ("odds", "line")})
        if "-v" in sys.argv:
            for x in leg.get("breakdown") or []:
                print("     |", x)


if __name__ == "__main__":
    main()
