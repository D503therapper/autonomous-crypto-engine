"""12/28 PICK WINNERS IN EVERY SPORT - the one-league replay rig (rebuild_1228/rig.py) pointed at FOOTBALL: the same
Funnel (dogs_1117/funnel6.py - every board day the way the 8 AM post builds it at the CLOSING price, today's code,
every dated 2026 gate open, no injury reports), with ONE change: a football SPREAD candidate keeps its row too (the
Monday / Thursday night pick may be a spread). Rows -> ~/.cache/d503_winners1228/rows (never the repo).
Usage: python results/studies/winners_1228/rig.py nfl 2018-08-01 2026-12-27 /path/out.jsonl"""
import os, sys, types
from datetime import datetime, timedelta
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["REPLAY_PARAMS_DIR"] = os.path.join(os.path.expanduser("~"), ".cache", "d503_winners1228", "params_" + sys.argv[1])
F6 = os.path.join(os.path.dirname(HERE), "dogs_1117", "funnel6.py")
src = open(F6).read()
OLD = 'if c.get("league") == "mlb" or c.get("market") != "ml":'
assert OLD in src
src = src.replace(OLD, 'if c.get("league") == "mlb" or c.get("market") not in ("ml", "spread"):')
f6 = types.ModuleType("funnel6")
f6.__file__ = F6
exec(compile(src, F6, "exec"), f6.__dict__)
import json, time             # noqa: E402


def main(lg, start, end, out):
    t0 = time.time()
    games = {k: g for k, g in f6.sd.load_games().items() if g.get("league") == lg}
    cache = f6.sp.load()
    rp = f6.Funnel(games, cache)
    d0 = datetime.strptime(start, "%Y-%m-%d").date()
    d1 = datetime.strptime(end, "%Y-%m-%d").date()
    for day in sorted(d for d in rp.by_day if d < d0):
        for g in rp.by_day[day]:
            rp.hist[g["id"]] = g
    n = 0
    with open(out, "w") as f:
        d = d0
        while d <= d1:
            try:
                rows = rp.day(d)
            except Exception as e:  # noqa: BLE001
                print(f"{d}: FAILED {str(e)[:160]}", flush=True)
                rp.feed(d)
                rows = []
            for r in rows:
                f.write(json.dumps(r, default=str) + "\n")
            f.flush()
            n += len(rows)
            if d.day in (1, 15) or d == d1:
                print(f"{d}: {n} rows so far, {time.time() - t0:.0f}s", flush=True)
            d += timedelta(days=1)
    print(f"done: {n} rows in {time.time() - t0:.0f}s -> {out}")


if __name__ == "__main__":
    main(*sys.argv[1:5])
