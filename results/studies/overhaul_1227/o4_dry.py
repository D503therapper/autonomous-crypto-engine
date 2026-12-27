"""12/27 - THE PROFIT OVERHAUL: a dry run of the candidate rows for a day, offline off the files as they stand, with
THE CORE BOARD's cut applied - what stays on the board's pool and what comes off. No injury read offline (None), so
the sure-out rule is not exercised here (its test is test_overhaul_1227_an_unsure_out_*). Nothing is written.
python results/studies/overhaul_1227/o4_dry.py 2026-12-28 > results/studies/overhaul_1227/o4_dry.out"""
import json
import sys
from collections import Counter
from datetime import datetime, timezone, date

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402
import sports  # noqa: E402
import sports_verify, sports_gameday  # noqa: E402,E401
sports_verify.ON[0] = False
sports_gameday.ON[0] = False

day = sys.argv[1] if len(sys.argv) > 1 else "2026-12-28"
y, m, d = (int(x) for x in day.split("-"))
games = sd.load_games()
model = json.load(open("data/sports/model.json"))
sports.load_states(games)
now = datetime(y, m, d, 16, 0, tzinfo=timezone.utc)
cands = sports.candidates(games, model, now, date(y, m, d), {})
print(f"== {day} at 8 AM PT: {len(cands)} rows off the files")
said = []
kept = sports.core_board(cands, say=said.append)
for s in said:
    print(s)
n = Counter((c["league"], c.get("market"), "dog" if (c.get("odds") or 0) >= 100 else "fav") for c in cands)
k = Counter((c["league"], c.get("market"), "dog" if (c.get("odds") or 0) >= 100 else "fav") for c in kept)
for key in sorted(n):
    print(f"   {key[0]:6s} {str(key[1]):7s} {key[2]:4s} rows {n[key]:3d} -> on the board's pool {k.get(key, 0):3d}")
for c in cands:
    w = sports.core_off(c)
    if w:
        print(f"   OFF {c['league']:6s} {c['team']:18s} {c['odds']:+5d} - {w}")
