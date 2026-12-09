"""12/9 daily studies - the board check: the game-file facts behind today's three college hoops cards (each team's season
games with home / road / D1, the box sums the cards quote - the glass, the threes both ways, the line, the halves, the
covers, the record as the dog / the favorite).
python results/studies/daily_1209/card_facts.py"""
import glob
import json
import os
import sys

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd          # noqa: E402
import sports_card_check as cc    # noqa: E402

GIDS = ("ncaab:401911045", "ncaab:401921886", "ncaab:401921743")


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
                    int(us), int(them), k, g["away"] if home else g["home"], g))
    return sorted(out, key=lambda x: x[0])


def pair(x):
    try:
        a, b = str(x).split("-")
        return float(a), float(b)
    except ValueError:
        return 0.0, 0.0


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def halves(g, home):
    try:
        h = [int(v) for v in str(g.get("ls_home") or g.get("line_home") or "").split(",") if v != ""]
        a = [int(v) for v in str(g.get("ls_away") or g.get("line_away") or "").split(",") if v != ""]
    except ValueError:
        return None
    if len(h) < 2 or len(a) < 2:
        return None
    return (sum(h[1:]), sum(a[1:])) if home else (sum(a[1:]), sum(h[1:]))


def main():
    games = sd.load_games()
    d1 = cc.d1_set(games)
    box = teambox("ncaab")
    for gid in GIDS:
        g = games[gid]
        print("=====", gid, g["away_name"], "@", g["home_name"], g["start"], g["status"], "neutral", g.get("neutral"),
              "| ml", g.get("ml_away"), g.get("ml_home"), "total", g.get("total"), "spread_home", g.get("spread_home"),
              "| ranks", g.get("rank_away"), g.get("rank_home"), "| keys with ls:", [k for k in g if k.startswith(("ls", "line_"))][:6])
        for side in ("away", "home"):
            tid = g[side]
            ss = season(games, "ncaab", tid, g["start"])
            n = len(ss)
            w = sum(x[3] > x[4] for x in ss)
            hn = [x for x in ss if x[1] == "H"]
            rn = [x for x in ss if x[1] == "A"]
            print(f"  {g[side + '_name']}: {w}-{n - w}, home {sum(x[3] > x[4] for x in hn)}-{sum(x[3] < x[4] for x in hn)}, "
                  f"true road {sum(x[3] > x[4] for x in rn)}-{sum(x[3] < x[4] for x in rn)}; pts {sum(x[3] for x in ss) / max(n, 1):.1f}-{sum(x[4] for x in ss) / max(n, 1):.1f}")
            tot = {k: 0.0 for k in ("n", "reb", "oreb", "tpm", "tpa", "otpm", "otpa", "fta", "ofta", "pf", "pa")}
            close5 = [x for x in ss if abs(x[3] - x[4]) <= 5]
            fav = dog = favw = dogw = cov = covn = 0
            for x in ss:
                gg = x[7]
                isd1 = (not d1) or x[6] in d1
                b = box.get(x[5]) or {}
                me, th = b.get(tid) or {}, b.get(x[6]) or {}
                home = gg["home"] == tid
                ml = gg.get("ml_home" if home else "ml_away")
                sp = gg.get("spread_home")
                cv = ""
                try:
                    if sp not in (None, ""):
                        spm = float(sp) if home else -float(sp)
                        d = x[3] - x[4] + spm
                        cv = "cov" if d > 0 else "no" if d < 0 else "push"
                        covn += d != 0
                        cov += d > 0
                except (TypeError, ValueError):
                    pass
                try:
                    if ml not in (None, ""):
                        if float(ml) < 0:
                            fav += 1
                            favw += x[3] > x[4]
                        else:
                            dog += 1
                            dogw += x[3] > x[4]
                except (TypeError, ValueError):
                    pass
                tp, otp = pair(me.get("threePointFieldGoalsMade-threePointFieldGoalsAttempted")), pair(th.get("threePointFieldGoalsMade-threePointFieldGoalsAttempted"))
                ft, oft = pair(me.get("freeThrowsMade-freeThrowsAttempted")), pair(th.get("freeThrowsMade-freeThrowsAttempted"))
                if isd1 and me and th:
                    tot["n"] += 1
                    tot["reb"] += num(me.get("totalRebounds"))
                    tot["oreb"] += num(th.get("totalRebounds"))
                    tot["tpm"] += tp[0]; tot["tpa"] += tp[1]; tot["otpm"] += otp[0]; tot["otpa"] += otp[1]
                    tot["fta"] += ft[1]; tot["ofta"] += oft[1]
                    tot["pf"] += x[3]; tot["pa"] += x[4]
                print("     ", x[0], x[1], x[2], f"{x[3]}-{x[4]}", "D1" if isd1 else "non-D1", "| ml", ml, "sp_home", sp, cv,
                      "| reb", me.get("totalRebounds"), th.get("totalRebounds"), "3s", me.get("threePointFieldGoalsMade-threePointFieldGoalsAttempted"),
                      "opp3s", th.get("threePointFieldGoalsMade-threePointFieldGoalsAttempted"), "fta", ft[1], "opp fta", oft[1], "2nd half", halves(gg, home))
            k = max(tot["n"], 1)
            print(f"    D1 box sums ({int(tot['n'])} games): reb margin {(tot['reb'] - tot['oreb']) / k:+.1f} ({tot['reb'] / k:.1f}-{tot['oreb'] / k:.1f}); "
                  f"own 3s {tot['tpm']:.0f}/{tot['tpa']:.0f}; opp 3s {tot['otpm']:.0f}/{tot['otpa']:.0f} ({100 * tot['otpm'] / max(tot['otpa'], 1):.0f}%); "
                  f"FTA {tot['fta'] / k:.1f} a game, opp FTA {tot['ofta'] / k:.1f}; pts {tot['pf'] / k:.1f}-{tot['pa'] / k:.1f}")
            print(f"    as the favorite {favw}-{fav - favw}, as the dog {dogw}-{dog - dogw}; covers {cov} of {covn}; games inside 5: won {sum(x[3] > x[4] for x in close5)} of {len(close5)}")


if __name__ == "__main__":
    main()
