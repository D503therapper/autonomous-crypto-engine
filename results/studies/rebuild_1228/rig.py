"""12/28 THE DEEP REBUILD - the replay rig, ONE LEAGUE AT A TIME, on today's code (dogs_1117/funnel6.py's Funnel, the
games of the other leagues left out so eight hockey seasons run in an hour instead of a day). Every moneyline
candidate of every board day the way the 8 AM post builds it at the CLOSING price, no injury reports, every dated
2026 gate open (the code that posts on 12/28). Rows -> ~/.cache/d503_rebuild1228/rows (never the repo).
The 2018-23 hockey seasons are the ones the 12/22 audit's rig never ran (its rows start 10/2023).
Usage: python results/studies/rebuild_1228/rig.py nhl 2018-10-01 2020-09-30 /path/out.jsonl"""
import os, sys
from datetime import datetime, timedelta
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["REPLAY_PARAMS_DIR"] = os.path.join(os.path.expanduser("~"), ".cache", "d503_rebuild1228", "params_" + sys.argv[1])
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "dogs_1117"))
import funnel6 as f6          # noqa: E402  (chdirs to the repo, opens the dated gates)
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
