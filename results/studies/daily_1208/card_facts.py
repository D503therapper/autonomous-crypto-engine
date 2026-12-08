"""12/8 daily studies - the board check: the game-file facts behind today's three cards and the early over (each team's
season games with home / road, one-goal games, the box sums the cards quote).
python results/studies/daily_1208/card_facts.py"""
import glob
import json
import os
import sys

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd          # noqa: E402

GIDS = ("nhl:401892887", "ncaab:401922034", "nhl:401892890", "ncaab:401922234")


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


def season(games, lg, tid, before):
    y, m = int(before[:4]), int(before[5:7])
    lo = f"{y if m >= 7 else y - 1}-07-01"
    out = []
    for k, g in games.items():
        if g["league"] != lg or g["status"] != "final" or not lo <= g["start"] < before:
            continue
        if str(g.get("stype") or "2") != "2" or tid not in (g["home"], g["away"]):
            continue
        home = g["home"] == tid
        try:
            us, them = (float(g["home_score"]), float(g["away_score"])) if home else (float(g["away_score"]), float(g["home_score"]))
        except (KeyError, TypeError, ValueError):
            continue
        out.append((g["start"][:16], "N" if str(g.get("neutral") or "0") == "1" else "H" if home else "A", g["away_name"] if home else g["home_name"],
                    int(us), int(them), k, g["away"] if home else g["home"]))
    return sorted(out)


def num(x):
    try:
        return float(str(x).split("-")[0])
    except ValueError:
        return 0.0


def main():
    games = sd.load_games()
    for gid in GIDS:
        g = games[gid]
        lg = g["league"]
        box = teambox(lg)
        print("=====", gid, g["away_name"], "@", g["home_name"], g["start"], g["status"], "neutral", g.get("neutral"),
              "| ml", g.get("ml_away"), g.get("ml_home"), "total", g.get("total"), "spread_home", g.get("spread_home"))
        for side in ("away", "home"):
            tid = g[side]
            ss = season(games, lg, tid, g["start"])
            n = len(ss)
            w = sum(a > b for _, _, _, a, b, *_ in ss)
            hw = sum(a > b for _, s, _, a, b, *_ in ss if s == "H")
            hn = sum(s == "H" for _, s, *_ in ss)
            rw = sum(a > b for _, s, _, a, b, *_ in ss if s == "A")
            rn = sum(s == "A" for _, s, *_ in ss)
            one = [(x[2], x[3], x[4]) for x in ss if abs(x[3] - x[4]) == 1]
            print(f"  {g[side + '_name']}: {w}-{n - w}, home {hw}-{hn - hw}, road {rw}-{rn - rw}; one-goal/pt games {len(one)} "
                  f"(won {sum(a > b for _, a, b in one)}); third/halves n/a")
            for x in ss[-(40 if lg == "nhl" else 16):]:
                b = (box.get(x[5]) or {})
                me, th = b.get(tid) or {}, b.get(x[6]) or {}
                if lg == "nhl":
                    extra = f"shots {me.get('shotsTotal')}-{th.get('shotsTotal')} pp {me.get('powerPlayGoals')}/{me.get('powerPlayOpportunities')} their pp {th.get('powerPlayGoals')}/{th.get('powerPlayOpportunities')}"
                else:
                    extra = (f"reb {me.get('totalRebounds')}-{th.get('totalRebounds')} fg {me.get('fieldGoalsMade-fieldGoalsAttempted')} opp fg {th.get('fieldGoalsMade-fieldGoalsAttempted')} "
                             f"paint {me.get('pointsInPaint')}-{th.get('pointsInPaint')} ft {me.get('freeThrowsMade-freeThrowsAttempted')} opp ft {th.get('freeThrowsMade-freeThrowsAttempted')}")
                print("     ", x[0], x[1], x[2], f"{x[3]}-{x[4]}", "|", extra)
            if lg == "nhl":
                tot = {k: 0.0 for k in ("sf", "sa", "ppg", "ppo", "pkga", "pko")}
                for x in ss:
                    b = (box.get(x[5]) or {})
                    me, th = b.get(tid), b.get(x[6])
                    if not me or not th:
                        continue
                    tot["sf"] += num(me.get("shotsTotal")); tot["sa"] += num(th.get("shotsTotal"))
                    tot["ppg"] += num(me.get("powerPlayGoals")); tot["ppo"] += num(me.get("powerPlayOpportunities"))
                    tot["pkga"] += num(th.get("powerPlayGoals")); tot["pko"] += num(th.get("powerPlayOpportunities"))
                print("    season box sums:", tot, "shots a game", round(tot["sf"] / max(n, 1), 1), round(tot["sa"] / max(n, 1), 1))
                l10 = ss[-10:]
                print("    last 10: shots for", sum(num(((box.get(x[5]) or {}).get(tid) or {}).get("shotsTotal")) for x in l10),
                      "goals", sum(x[3] for x in l10), "wins", sum(x[3] > x[4] for x in l10))


if __name__ == "__main__":
    main()
