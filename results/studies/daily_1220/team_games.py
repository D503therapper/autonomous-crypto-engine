"""12/20 daily (the 12/19 reader) studies - the board check: each posted team's games this season off the game files (score, the
closing spread, covered or not, D1 or not), to check every card number by hand.
python results/studies/daily_1220/team_games.py"""
import sys
sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402

WHO = (("nfl", "Steelers"), ("nfl", "Ravens"), ("nfl", "Cowboys"), ("nfl", "Rams"), ("nhl", "Ducks"), ("nhl", "Oilers"),
       ("ncaab", "FAU"), ("ncaab", "Colorado St"), ("ncaab", "North Texas"), ("ncaab", "Bethune"), ("ncaab", "Army"),
       ("ncaab", "Rutgers"), ("ncaab", "Bryant"), ("ncaab", "Delaware"))


def main():
    games = sd.load_games()
    try:
        import sports_ncaab_box as nb
        d1 = nb.d1_ids() if hasattr(nb, "d1_ids") else None
    except Exception:
        d1 = None
    for lg, name in WHO:
        rows = [g for g in games.values() if g["league"] == lg and g["start"] >= ("2026-11-01" if lg == "ncaab" else "2026-09-01")
                and name in (g["home_name"], g["away_name"]) and g["status"] == "final"]
        rows.sort(key=lambda g: g["start"])
        print("=====", name, len(rows))
        w = l = cov = nc = 0
        for g in rows:
            home = g["home_name"] == name
            us, th = (int(g["home_score"]), int(g["away_score"])) if home else (int(g["away_score"]), int(g["home_score"]))
            opp = g["away_name"] if home else g["home_name"]
            sp = g.get("spread_home")
            c = ""
            if sp not in ("", None):
                s = float(sp) if home else -float(sp)
                m = us - th + s
                c = "cov" if m > 0 else ("no" if m < 0 else "push")
                cov += m > 0
                nc += m < 0
            w += us > th
            l += us < th
            ml = g["ml_home"] if home else g["ml_away"]
            print("  ", g["start"][:10], "H" if home else ("N" if g["neutral"] == "1" else "A"), opp, us, th,
                  "sp", (sp if home else (-float(sp) if sp else "")), c, "ml", ml,
                  "" if d1 is None else ("D1" if (g["home"] in d1 and g["away"] in d1) else "nonD1"))
        print("   record", w, l, "ATS", cov, nc)


if __name__ == "__main__":
    main()
