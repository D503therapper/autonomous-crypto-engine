"""BUILD - the international tour file (WTT / ITTF events 2021-26; the Setka / Liga Pro rows in the source carry no
price and are left out).

Source: the public repo ValentinMartine/table_tennis_predictions (commit 5cccd072, it carries a LICENSE file),
data/tt_matches.db (SQLite): 29,000 matches, about 1,430 of them (10/2025 - 4/2026) with the pre-match moneyline the
SofaScore site displayed (odds_source "sofascore" / "sofascore_hist"; no bookmaker name, no read time).

    python3 build_wtt.py <tt_matches.db> <out.csv.gz>"""
import csv
import gzip
import sqlite3
import sys

DB, OUT = sys.argv[1], sys.argv[2]
c = sqlite3.connect("file:" + DB + "?mode=ro", uri=True)
q = """select m.id, co.name, coalesce(p1.gender, ''), m.played_at, p1.name, p2.name, m.score_p1, m.score_p2,
              coalesce(m.sets_detail, ''), m.odds_p1, m.odds_p2, m.winner, m.is_walkover
       from matches m join competitions co on co.id = m.competition_id
       join players p1 on p1.id = m.player1_id join players p2 on p2.id = m.player2_id
       where co.comp_type = 'international' order by m.played_at"""
out = []
for r in c.execute(q):
    if r[12] or r[6] is None or r[7] is None or r[6] == r[7]:
        continue
    out.append({"id": "w%d" % r[0], "league": r[1], "gender": "", "start": r[3][:19], "p1": r[4], "p2": r[5],
                "s1": r[6], "s2": r[7], "sets": "", "o1": r[9] or "", "o2": r[10] or ""})
with gzip.open(OUT, "wt", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
    w.writeheader()
    w.writerows(out)
print(len(out), "matches;", sum(1 for r in out if r["o1"]), "with a price;", out[0]["start"], "->", out[-1]["start"])
