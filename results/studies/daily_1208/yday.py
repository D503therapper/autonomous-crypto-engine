"""12/4 daily studies - yesterday's graded picks (the board, the journal row, the live log) as stored.
python results/studies/daily_1208/yday.py [day]"""
import json
import sys

D = sys.argv[1] if len(sys.argv) > 1 else "2026-12-03"
KEYS = ("team", "opp", "odds", "units", "p", "p_market", "raw_own", "dog_read", "dog_read_parts", "reasons", "result",
        "why_line", "review", "hurt", "outs", "opp_outs", "g_role_me", "g_role_opp", "floor_score", "rep_status")


def main():
    for r in json.load(open("data/sports/picks.json")):
        if r.get("date") == D:
            leg = r["legs"][0]
            print({k: v for k, v in r.items() if k != "legs"})
            for k in KEYS:
                if k in leg:
                    print("   ", k, ":", json.dumps(leg[k], ensure_ascii=False)[:500])
            print("    other keys:", [k for k in leg if any(w in k for w in ("clos", "grad", "rev", "upd", "goal", "final", "fresh", "news"))])
            for k in leg:
                if any(w in k for w in ("clos", "upd", "fresh", "news", "final")):
                    print("    ", k, ":", json.dumps(leg[k], ensure_ascii=False)[:600])
            for x in leg.get("breakdown", []):
                print("       |", x)
    j = json.load(open("data/sports/pick_journal.json"))
    rows = j if isinstance(j, list) else (j.get("rows") or j.get("picks") or [])
    print("journal:", type(j).__name__, (list(j.keys())[:8] if isinstance(j, dict) else len(j)))
    for r in rows:
        if D in json.dumps(r)[:400]:
            print("  J", json.dumps(r, ensure_ascii=False)[:1200])
    lv = json.load(open("data/sports/live_log.json"))
    rows = lv if isinstance(lv, list) else (lv.get("bets") or lv.get("log") or [])
    print("live log:", type(lv).__name__, (list(lv.keys())[:8] if isinstance(lv, dict) else len(lv)))
    for r in rows[-40:]:
        s = json.dumps(r, ensure_ascii=False)
        if "2026-12-04" in s or "2026-12-05T0" in s:
            print("  L", s[:500])


if __name__ == "__main__":
    main()
