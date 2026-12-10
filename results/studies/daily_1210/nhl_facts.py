"""12/10 daily studies - the board check: the game-file facts behind today's two hockey cards (each team's season
games with site and score, the shots both ways, the power play / the kill, the first period, the record as the dog /
the favorite, the meetings this season, the common opponent).
python results/studies/daily_1210/nhl_facts.py"""
import glob
import json
import os
import sys

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd          # noqa: E402

GIDS = ("nhl:401892898", "nhl:401892902")


def teambox(lg):
    out = {}
    for f in [os.path.join(sd.DATA, "teamstats", f"{lg}.jsonl")] + sorted(glob.glob(os.path.join(sd.DATA, "teamstats", lg, "*.jsonl"))):
        if os.path.exists(f):
            for ln in open(f):
                try:
                    r = json.loads(ln)
                except ValueError:
                    continue
                out[r["gid"]] = r["teams"]
    return out


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def first(g, home):
    try:
        h = [int(v) for v in str(g.get("ls_home") or "").split(",") if v != ""]
        a = [int(v) for v in str(g.get("ls_away") or "").split(",") if v != ""]
    except ValueError:
        return None
    if not h or not a:
        return None
    return (h[0], a[0]) if home else (a[0], h[0])


def main():
    games = sd.load_games()
    box = teambox("nhl")
    for gid in GIDS:
        g = games[gid]
        print("=====", gid, g["away_name"], g.get("ml_away"), "@", g["home_name"], g.get("ml_home"), g["start"], g["status"],
              "| open", g.get("ml_away_open"), g.get("ml_home_open"), "| inj", g.get("inj_away"), g.get("inj_home"),
              "| goalies", g.get("goalie_away"), g.get("goalie_home"))
        for side in ("away", "home"):
            tid = g[side]
            ss = sorted([x for x in games.values() if x["league"] == "nhl" and x["status"] == "final" and "2026-09-25" <= x["start"] < g["start"]
                         and str(x.get("stype") or "2") == "2" and tid in (x["home"], x["away"])], key=lambda x: x["start"])
            rows = []
            for x in ss:
                home = x["home"] == tid
                us, th = (int(x["home_score"]), int(x["away_score"])) if home else (int(x["away_score"]), int(x["home_score"]))
                oid = x["away"] if home else x["home"]
                b = box.get(f"nhl:{x['id']}" if not str(x.get("id", "")).startswith("nhl:") else x["id"]) or box.get(next(k for k, v in games.items() if v is x)) or {}
                me, op = b.get(tid) or {}, b.get(oid) or {}
                ml = x.get("ml_home" if home else "ml_away")
                rows.append((x["start"][:10], "H" if home else "A", x["away_name"] if home else x["home_name"], us, th, ml,
                             num(me.get("shotsTotal")), num(op.get("shotsTotal")), num(me.get("powerPlayGoals")), num(me.get("powerPlayOpportunities")),
                             num(op.get("powerPlayGoals")), num(op.get("powerPlayOpportunities")), first(x, home), bool(me)))
            n = len(rows)
            w = sum(r[3] > r[4] for r in rows)
            hn, rn = [r for r in rows if r[1] == "H"], [r for r in rows if r[1] == "A"]
            print(f"  {g[side + '_name']}: {w}-{n - w}; home {sum(r[3] > r[4] for r in hn)}-{sum(r[3] < r[4] for r in hn)}, road {sum(r[3] > r[4] for r in rn)}-{sum(r[3] < r[4] for r in rn)}")
            for r in rows[-14:]:
                print("     ", r[0], r[1], r[2], f"{r[3]}-{r[4]}", "ml", r[5], "shots", r[6], r[7], "pp", r[8], r[9], "pk against", r[10], r[11], "1st", r[12])
            bx = [r for r in rows if r[13]]
            l10 = bx[-10:]
            l5 = bx[-5:]
            k = max(len(bx), 1)
            print(f"    shots, last 10 box games: {sum(r[6] for r in l10):.0f} for, {sum(r[7] for r in l10):.0f} against; last 5 a night {sum(r[6] for r in l5) / max(len(l5), 1):.1f}; "
                  f"season a night {sum(r[6] for r in bx) / k:.1f} for, {sum(r[7] for r in bx) / k:.1f} against ({len(bx)} box games)")
            print(f"    power play {sum(r[8] for r in bx):.0f} for {sum(r[9] for r in bx):.0f}; the kill: {sum(r[10] for r in bx):.0f} against in {sum(r[11] for r in bx):.0f}")
            f10 = [r[12] for r in rows[-10:] if r[12]]
            print(f"    first period, last 10: {sum(a for a, _ in f10)} for, {sum(b for _, b in f10)} against; last 10 won {sum(r[3] > r[4] for r in rows[-10:])}")
            dog = [r for r in rows if r[5] not in (None, "") and float(r[5]) > 0]
            fav = [r for r in rows if r[5] not in (None, "") and float(r[5]) < 0]
            one = [r for r in rows if abs(r[3] - r[4]) == 1]
            print(f"    as the dog {sum(r[3] > r[4] for r in dog)}-{sum(r[3] < r[4] for r in dog)}, as the favorite {sum(r[3] > r[4] for r in fav)}-{sum(r[3] < r[4] for r in fav)}; "
                  f"one-goal games won {sum(r[3] > r[4] for r in one)} of {len(one)}; lost by 3+ at home: "
                  f"{[(r[0], r[2], f'{r[3]}-{r[4]}') for r in hn if r[4] - r[3] >= 3]}; on the road: {[(r[0], r[2], f'{r[3]}-{r[4]}') for r in rn if r[4] - r[3] >= 3]}")
            other = g["home_name"] if side == "away" else g["away_name"]
            print("    meetings this season:", [(r[0], r[1], f"{r[3]}-{r[4]}") for r in rows if r[2] == other])
            print("    vs the Penguins:", [(r[0], r[1], f"{r[3]}-{r[4]}") for r in rows if r[2] == "Penguins"])


if __name__ == "__main__":
    main()
