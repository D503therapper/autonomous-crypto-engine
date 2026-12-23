"""12/23 - FABLE DECIDES (II), call 2: every NBA moneyline dog we bet since 10/25 - was it on its own second night
(sports_sched.second_night on the game files, the 29-hour clock), what did the close do, how did it end.
python results/studies/decisions_1223/d_second_night.py > results/studies/decisions_1223/d_second_night_out.txt"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402
import sports_sched as ss  # noqa: E402


def dec(o):
    return 1 + (o / 100 if o > 0 else 100 / -o)


games = sd.load_games("nba")
J = json.load(open("data/sports/pick_journal.json"))
n = [0, 0, 0.0, 0.0]
m = [0, 0, 0.0]
mv_sn, mv_rest = [], []
for p in json.load(open("data/sports/picks.json")):
    if p.get("date", "") < "2026-10-25" or len(p.get("legs") or []) != 1 or p.get("status") not in ("won", "lost") or not p.get("units"):
        continue
    l = p["legs"][0]
    if l.get("league") != "nba" or l.get("market", "ml") != "ml" or (l.get("odds") or 0) < 100:
        continue
    g = games.get(l["game_id"]) or {}
    sn = ss.second_night(games, "nba", g.get(l["side"]), g.get("start") or l.get("start"))
    j = next((r for r in J if r.get("date") == p["date"] and r.get("game_id") == l["game_id"] and r.get("market") == "ml"), {})
    cl = j.get("close")
    mv = None if cl in (None, "") else 100 * (1 / dec(cl) - 1 / dec(l["odds"]))
    pnl = p["units"] * (dec(l["odds"]) - 1) if p["status"] == "won" else -p["units"]
    if mv is not None:
        (mv_sn if sn is True else mv_rest).append(mv)
    if sn is True:
        n[0] += p["status"] == "won"
        n[1] += 1
        n[2] += pnl
        n[3] += p["units"]
    if mv is not None and mv <= -2:
        m[0] += p["status"] == "won"
        m[1] += 1
        m[2] += pnl
    print(f"{p['date']} {l['team']:<14} {l['odds']:+4d} {p['units']:g}u {p['kind']:<5} {p['status']:<4} second night: {str(sn):<5} "
          f"close {cl if cl not in (None, '') else '-'} ({'' if mv is None else format(mv, '+.1f') + ' pts our way'}) out at the post: {', '.join(map(str, (l.get('outs') or [])[:4])) or '-'}")
print()
print(f"NBA dogs we bet on their OWN second night: {n[0]}-{n[1] - n[0]}, {n[2]:+.2f}u on {n[3]:g}u")
print(f"NBA dogs the close moved 2+ points against: {m[0]}-{m[1] - m[0]}, {m[2]:+.2f}u")
avg = lambda v: sum(v) / len(v) if v else 0.0                 # noqa: E731
med = lambda v: sorted(v)[len(v) // 2] if v else 0.0           # noqa: E731
print(f"the close against our price, points of win chance (+ = our way): on their second night {avg(mv_sn):+.2f} on {len(mv_sn)} "
      f"(median {med(mv_sn):+.1f}); every other NBA dog we bet {avg(mv_rest):+.2f} on {len(mv_rest)} (median {med(mv_rest):+.1f})")
