"""CHECK - is the 2026 file's price on the right player?  (study_2026.py: sides priced 4.00+ won 79 of 280 where the
price expected 52, sides at 1.25 or shorter 201 of 280 where it expected 228 - too strange to be the market.)

    python3 check_2026.py <clone of JKM872/zapasowy1903138-2>

For every priced + finished match: how often the favorite won, by where the match link points, the file (home / away
focus), the month, how long before the start the price was read - and whether the head-to-head count the same row
carries agrees with the price about who the favorite is."""
import collections
import glob
import json
import sys
from datetime import datetime

SRC = sys.argv[1]
rs = json.load(open(SRC + "/outputs/result_store.json"))
seen = set()
rows = []
for f in sorted(glob.glob(SRC + "/results/*table_tennis*.json")):
    try:
        d = json.load(open(f))
    except ValueError:
        continue
    gen = (d.get("generatedAt") or "")[:19]
    for m in d.get("matches", []):
        k = m.get("matchUrl")
        od = m.get("odds") or {}
        if not k or k in seen or not (od.get("home") and od.get("away")):
            continue
        r = rs.get(k)
        if not r or r.get("winner") not in ("home", "away"):
            continue
        seen.add(k)
        try:
            st = datetime.strptime(m["time"], "%d.%m.%Y %H:%M")
            lead = (st - datetime.strptime(gen, "%Y-%m-%dT%H:%M:%S")).total_seconds() / 3600
        except (ValueError, KeyError, TypeError):
            lead = None
        rows.append({"dom": k.split("/")[2], "focus": m.get("focus"), "src": m.get("source"), "mon": (m.get("time") or "")[3:10],
                     "oh": od["home"], "oa": od["away"], "win": r["winner"], "lead": lead, "h2h": m.get("h2h") or {},
                     "names": (m.get("homeTeam"), m.get("awayTeam"), r.get("home_team"), r.get("away_team")),
                     "file": f.rsplit("/", 1)[-1]})
print(len(rows), "priced + finished")


def table(title, keyfn):
    print("--", title, "(matches with a favorite at 1.35 or shorter: favorite won / n, the price's own share)")
    agg = collections.defaultdict(lambda: [0, 0, 0.0])
    for r in rows:
        lo, hi = min(r["oh"], r["oa"]), max(r["oh"], r["oa"])
        if lo > 1.35:
            continue
        fav = "home" if r["oh"] < r["oa"] else "away"
        a = agg[keyfn(r)]
        a[0] += 1
        a[1] += 1 if r["win"] == fav else 0
        a[2] += (1 / lo) / (1 / lo + 1 / hi)
    for k in sorted(agg, key=str):
        n, w, e = agg[k]
        print("   %-28s n %4d  favorite won %5.1f%%  price said %5.1f%%" % (k, n, 100 * w / n, 100 * e / n))


table("all", lambda r: "all")
table("by link", lambda r: r["dom"])
table("by file focus", lambda r: r["focus"])
table("by row source", lambda r: r["src"])
table("by month", lambda r: r["mon"])
table("by read lead", lambda r: "unknown" if r["lead"] is None else ("after start" if r["lead"] < 0 else ("0-3h" if r["lead"] < 3 else ("3-8h" if r["lead"] < 8 else "8h+"))))
table("names in the result store vs the row", lambda r: "same order" if (r["names"][0] == r["names"][2] or r["names"][2] is None) else (
    "SWAPPED" if r["names"][0] == r["names"][3] else "different spelling"))
# does the h2h count agree with the price about who is better?
agree = collections.Counter()
for r in rows:
    h = r["h2h"]
    if (h.get("homeWins") or 0) + (h.get("awayWins") or 0) >= 8 and abs(h["homeWins"] - h["awayWins"]) >= 6 and min(r["oh"], r["oa"]) <= 1.5:
        agree[("h2h says home" if h["homeWins"] > h["awayWins"] else "h2h says away", "price says home" if r["oh"] < r["oa"] else "price says away")] += 1
print("-- lopsided head to head (8+ meetings, 6+ apart) against a clear price favorite (1.50 or shorter):")
for k, v in sorted(agree.items()):
    print("  ", k, v)
ex = [r for r in rows if min(r["oh"], r["oa"]) <= 1.2 and (r["win"] == "home") != (r["oh"] < r["oa"])][:6]
for r in ex:
    print("   upset example:", r["file"], r["names"], r["oh"], r["oa"], r["win"], r["h2h"].get("homeWins"), r["h2h"].get("awayWins"), r["lead"])
