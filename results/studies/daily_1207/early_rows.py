"""12/2 daily studies - the early box's plays around a day (early.json), as stored.
python results/studies/daily_1207/early_rows.py 2026-12-01 2026-12-03"""
import json
import sys

KEYS = ("spot", "team", "pick", "market", "odds", "units", "start", "status", "result", "posted", "line", "total",
        "close", "pnl", "score", "game_id", "side")


def main():
    lo, hi = sys.argv[1], sys.argv[2]
    e = json.load(open("data/sports/early.json"))
    rows = e if isinstance(e, list) else e.get("picks") or []
    print(type(e).__name__, list(e.keys())[:8] if isinstance(e, dict) else len(e))
    for r in rows:
        if lo <= str(r.get("start", ""))[:10] <= hi:
            print({k: r.get(k) for k in KEYS if r.get(k) not in (None, "")})


if __name__ == "__main__":
    main()
