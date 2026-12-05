"""BUILD - the 2020-21 daily-league file (Setka Cup / TT Cup / Win Cup / Liga Pro Russia).

Source: the public repo bikerlfh/probetsapp (commit 4bdf4d1b) - a hobby project that saved Flashscore's table tennis day
pages 12/24/2020 - 4/15/2021: datasets/YYYYMMDD.csv (one CSV a day) and backup/20210316_probetspp.backup (a Postgres
dump, a tar; only the games / players / leagues tables are read - nothing else in the dump is touched).
"seen" / "upd" = when the project's own database first saved / last touched the row (the dump's clock, UTC-5, the
same clock as the start times) - the only hint of WHEN the price was read.
The price is the ONE pre-match moneyline Flashscore showed on its day page the day it was saved (one bookmaker, no
name, no time stamp, no open / close split) - about 13,000 of the 72,000 finished matches carry one.

    python3 build_2021.py <clone of probetsapp> <dir with the un-tarred backup> <out.csv.gz>

The raw files are NOT stored in our repo (scraped by a third party, no licence on the repo); this script rebuilds the
table from the pinned commit."""
import ast
import csv
import glob
import gzip
import re
import sys

SRC, DUMP, OUT = sys.argv[1], sys.argv[2], sys.argv[3]


def norm(n):
    return re.sub(r"\s+", " ", re.sub(r"\([^)]*\)", "", n or "")).strip()


def sets_str(ls):
    try:
        v = ast.literal_eval(ls.replace("true", "True").replace("false", "False").replace("null", "None"))
        return " ".join("%s-%s" % (s["home"], s["away"]) for s in v if s.get("home") is not None)
    except Exception:  # noqa: BLE001
        return ""


rows = {}
# ---- the dump (to 3/16)
leagues, players = {}, {}
for l in open(DUMP + "/3204.dat", encoding="utf-8"):
    p = l.rstrip("\n").split("\t")
    if len(p) >= 6:
        leagues[p[0]] = (p[5], p[4])
for l in open(DUMP + "/3200.dat", encoding="utf-8"):
    p = l.rstrip("\n").split("\t")
    if len(p) >= 7:
        players[p[0]] = norm(p[5])
for l in open(DUMP + "/3206.dat", encoding="utf-8"):
    p = l.rstrip("\n").split("\t")
    if len(p) < 14 or p[5] != "3":
        continue
    lg, g = leagues.get(p[11], ("?", "?"))
    rows[p[3]] = {"id": p[3], "league": lg, "gender": g, "start": p[4][:19], "p1": players.get(p[10], ""),
                  "p2": players.get(p[9], ""), "s1": p[6], "s2": p[7], "sets": sets_str(p[8]),
                  "o1": "" if p[13] == "\\N" else p[13], "o2": "" if p[12] == "\\N" else p[12],
                  "seen": p[1][:19], "upd": p[2][:19]}
# ---- the daily CSVs (to 4/15) - fill what the dump lacks; a price seen anywhere is kept (the first one seen)
for f in sorted(glob.glob(SRC + "/datasets/*.csv")):
    for r in csv.DictReader(open(f, encoding="utf-8"), delimiter=";"):
        if r["stage"] != "Finalizado":
            continue
        lg = re.sub(r"\s*\(.*", "", r["league"])
        day = f[-12:-4]
        st = r["start_dt"][:19] or "%s-%s-%s 00:00:00" % (day[:4], day[4:6], day[6:])
        new = {"id": r["external_id"], "league": lg, "gender": r["gender"], "start": st,
               "p1": norm(r["home_player"]), "p2": norm(r["away_player"]), "s1": r["home_score"], "s2": r["away_score"],
               "sets": sets_str(r["line_score"]), "o1": r["h_odds"], "o2": r["a_odds"], "seen": "", "upd": ""}
        old = rows.get(new["id"])
        if old is None:
            rows[new["id"]] = new
        else:
            if not old["o1"] and new["o1"]:
                old["o1"], old["o2"] = new["o1"], new["o2"]
            if old["start"][11:] == "00:00:00" and new["start"][11:] != "00:00:00":
                old["start"] = new["start"]
out = sorted(rows.values(), key=lambda r: (r["start"], r["id"]))
out = [r for r in out if r["p1"] and r["p2"] and r["s1"].isdigit() and r["s2"].isdigit() and r["s1"] != r["s2"]]
with gzip.open(OUT, "wt", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
    w.writeheader()
    w.writerows(out)
print(len(out), "finished matches;", sum(1 for r in out if r["o1"] and r["o2"]), "with a price;",
      sum(1 for r in out if r["start"][11:] != "00:00:00"), "with a start time;", out[0]["start"], "->", out[-1]["start"])
