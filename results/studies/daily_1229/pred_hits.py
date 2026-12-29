"""12/29 board check - why the Predators' dog score went 4.0 (the 5:38 AM preview) -> 6.01 (the 8 AM board): the
"out-hitting people" +2 (top quarter of the league on hits margin, last 10). Read with and without the 12/28 games.
python results/studies/daily_1229/pred_hits.py"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT); os.chdir(ROOT)
import sports_data as sd, sports_model as sm, sports_form as sf  # noqa

games = sd.load_games() if hasattr(sd, "load_games") else None
if games is None:
    import sports
    games = sports.sd.games()
rows = sf._nhl_team_rows()
by = {r["gid"]: r for r in rows}


def read(upto):
    hits = {}
    for g in sorted(sm.finals(games, "nhl"), key=lambda g: g["start"]):
        r = by.get(g["id"])
        if not r or (g.get("stype") or "2") != "2" or g["start"] > upto or g["start"] < "2026-11-19":
            continue
        tm = r.get("teams") or {}
        try:
            hh, ha = float(tm[str(g["home"])]["hits"]), float(tm[str(g["away"])]["hits"])
        except (KeyError, ValueError, TypeError):
            continue
        hits.setdefault(g["home_name"] if "home_name" in g else g["home"], []).append((g["start"][:10], hh - ha))
        hits.setdefault(g["away_name"] if "away_name" in g else g["away"], []).append((g["start"][:10], ha - hh))
    hm = {t: sum(v for _, v in q[-10:]) / 10 for t, q in hits.items() if len(q) >= 10}
    cut = sorted(hm.values())[int(len(hm) * 0.75)]
    return hm, cut, hits


for upto in ("2026-12-28T12:00Z", "2026-12-29T16:00Z"):
    hm, cut, hits = read(upto)
    k = [t for t in hm if "Predators" in str(t) or str(t) == "27"]
    for t in k:
        print(upto, "teams", len(hm), "cut", round(cut, 2), "Predators", round(hm[t], 2), "top" if hm[t] >= cut else "not top", "last", hits[t][-2:])

# the preview's likely state: the Predators' own 12/28 box in, the rest of last night's not yet
hm0, cut0, hits0 = read("2026-12-28T12:00Z")
hm1, cut1, hits1 = read("2026-12-29T16:00Z")
t = [t for t in hm1 if "Predators" in str(t) or str(t) == "27"][0]
mix = dict(hm0); mix[t] = hm1[t]
opp = [o for o in hm1 if o != t and hits1[o][-1][0] == "2026-12-29" and hits1[o][-1][1] == 8.0]
for o in opp:
    mix[o] = hm1[o]
cut = sorted(mix.values())[int(len(mix) * 0.75)]
print("only the Predators' 12/28 game added: cut", round(cut, 2), "Predators", round(mix[t], 2), "top" if mix[t] >= cut else "NOT top")
print("rank of the Predators on the full read:", sorted(hm1.values(), reverse=True).index(hm1[t]) + 1, "of", len(hm1))
