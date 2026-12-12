"""12/9 daily studies - yesterday's picks: the box-score facts behind each result (the glass for the hoops dog, the shots /
power plays for the hockey games), the pick audit's row for the day and the close record's rows.
python results/studies/daily_1212/yday_box.py [day]"""
import glob
import json
import os
import sys

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd   # noqa: E402

D = sys.argv[1] if len(sys.argv) > 1 else "2026-12-08"
HOOPS = ("totalRebounds", "offensiveRebounds", "fieldGoalsMade-fieldGoalsAttempted", "threePointFieldGoalsMade-threePointFieldGoalsAttempted",
         "freeThrowsMade-freeThrowsAttempted", "turnovers", "pointsInPaint")
PUCK = ("shotsTotal", "powerPlayGoals", "powerPlayOpportunities", "giveaways", "takeaways", "faceoffsWon")


def box(lg, gid):
    for f in [os.path.join(sd.DATA, "teamstats", f"{lg}.jsonl")] + sorted(glob.glob(os.path.join(sd.DATA, "teamstats", lg, "*.jsonl"))):
        if os.path.exists(f):
            for ln in open(f):
                if gid in ln:
                    try:
                        r = json.loads(ln)
                    except ValueError:
                        continue
                    if r.get("gid") == gid:
                        return r["teams"]
    return {}


def main():
    games = sd.load_games()
    rows = [r for r in json.load(open("data/sports/picks.json")) if r.get("date") == D]
    gids = [(r["legs"][0]["game_id"], r["legs"][0]["team"]) for r in rows]
    for p in json.load(open("data/sports/early.json"))["picks"]:
        if D[:8] in str(p.get("start", "")) and str(p.get("start", ""))[:13] >= "2026-12-08T16" and str(p.get("start", ""))[:13] < "2026-12-09T16":
            gids.append((p["game_id"], p["team"]))
    for gid, team in gids:
        g = games.get(gid) or {}
        lg = g.get("league")
        b = box(lg, gid)
        print("==", team, "|", g.get("away_name"), g.get("away_score"), "@", g.get("home_name"), g.get("home_score"), "| ls", g.get("ls_away"), "/", g.get("ls_home"))
        for side in ("away", "home"):
            t = b.get(g.get(side)) or {}
            print("    ", g.get(side + "_name"), {k: t.get(k) for k in (PUCK if lg == "nhl" else HOOPS)})
    a = json.load(open("data/sports/pick_audit.json"))
    print("pick audit days:", sorted(k for k in a if k[:2] == "20")[-4:], "| other keys:", [k for k in a if k[:2] != "20"])
    print(json.dumps(a.get(D), ensure_ascii=False)[:3500])
    cc = a.get("card_check")
    if cc:
        print("card_check:", json.dumps(cc, ensure_ascii=False)[:1500])


if __name__ == "__main__":
    main()
