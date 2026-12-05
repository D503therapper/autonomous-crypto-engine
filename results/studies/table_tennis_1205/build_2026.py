"""BUILD - the 2026 file (mostly Setka Cup, some TT Cup / TT Elite Series / Czech Liga Pro), June - December 2026.

Source: the public repo JKM872/zapasowy1903138-2 (commit 48cc7142) - somebody's daily picks pipeline. Twice a day it
saved results/matches_<date>_table_tennis_aiscore_{home,away}.json: the day's upcoming matches with the head-to-head
count, each man's last-5 form and, when the scores site showed one, a pre-match moneyline ("SofaScore" - the price that
site displays, no bookmaker name). generatedAt = when the file was written, so every price has a READ TIME.
outputs/result_store.json holds the final score by match URL.

    python3 build_2026.py <clone> <out.csv.gz>

One row a match (the FIRST file that showed it with a price). The raw files are not stored in our repo."""
import csv
import glob
import gzip
import json
import sys
from datetime import datetime

SRC, OUT = sys.argv[1], sys.argv[2]
rs = json.load(open(SRC + "/outputs/result_store.json"))
rows = {}
n_all = 0
for f in sorted(glob.glob(SRC + "/results/*table_tennis*.json")):
    try:
        d = json.load(open(f))
    except ValueError:
        continue
    gen = (d.get("generatedAt") or "")[:19].replace("T", " ")
    for m in d.get("matches", []):
        n_all += 1
        k = m.get("matchUrl")
        od = m.get("odds") or {}
        if not k or k in rows or not (od.get("home") and od.get("away")):
            continue
        r = rs.get(k)
        if not r or r.get("status") != "finished" or r.get("winner") not in ("home", "away"):
            continue
        try:
            st = datetime.strptime(m["time"], "%d.%m.%Y %H:%M").strftime("%Y-%m-%d %H:%M:%S")
        except (ValueError, KeyError, TypeError):
            continue
        h = m.get("h2h") or {}
        fm = m.get("form") or {}
        rows[k] = {"id": k.rsplit("/", 1)[-1], "league": m.get("league") or "", "start": st, "read": gen,
                   "p1": m["homeTeam"], "p2": m["awayTeam"], "s1": r.get("score_home"), "s2": r.get("score_away"),
                   "win": 1 if r["winner"] == "home" else 2, "o1": od["home"], "o2": od["away"],
                   "book": od.get("bookmaker") or "", "h2h_n": h.get("total") or 0, "h2h_w1": h.get("homeWins") or 0,
                   "h2h_w2": h.get("awayWins") or 0, "form1": "".join(fm.get("home") or []),
                   "form2": "".join(fm.get("away") or []), "focus": m.get("focus") or ""}
out = sorted(rows.values(), key=lambda r: r["start"])
with gzip.open(OUT, "wt", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
    w.writeheader()
    w.writerows(out)
print(n_all, "rows read;", len(out), "matches with a price and a final;", out[0]["start"], "->", out[-1]["start"])
