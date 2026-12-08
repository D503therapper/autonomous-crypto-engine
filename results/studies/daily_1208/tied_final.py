"""12/8 daily studies - the premature tied "final" (the 12/7 Blue Jackets push): what the game files say about line
scores against the final score in the leagues that can't end tied. Does the sum of the line scores always equal the
stored final score (so a tied "final" whose line scores already name a winner can take the line-score total)? How
many stored finals are tied right now?
python results/studies/daily_1208/tied_final.py"""
import sys
from collections import Counter

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd  # noqa: E402


def main():
    games = sd.load_games()
    for lg in ("nhl", "nba", "ncaab", "ncaaf", "mlb"):
        c = Counter()
        bad = []
        for g in games.values():
            if g["league"] != lg or g["status"] != "final":
                continue
            try:
                hs, as_ = int(float(g["home_score"])), int(float(g["away_score"]))
            except (TypeError, ValueError, KeyError):
                c["no score"] += 1
                continue
            c["finals"] += 1
            if hs == as_:
                c["tied final in file"] += 1
            lh, la = g.get("ls_home") or "", g.get("ls_away") or ""
            if not lh or not la:
                c["no line score"] += 1
                continue
            try:
                sh, sa = sum(int(x) for x in lh.split(",")), sum(int(x) for x in la.split(","))
            except ValueError:
                c["bad line score"] += 1
                continue
            n = len(lh.split(","))
            c[f"periods {n}"] += 1
            if (sh, sa) == (hs, as_):
                c["line scores add up to the score"] += 1
                if lg == "nhl" and n >= 5:
                    c["shootout rows that add up"] += 1
            else:
                c["line scores do NOT add up"] += 1
                if lg == "nhl" and n >= 5:
                    c["shootout rows that do not add up"] += 1
                if len(bad) < 4:
                    bad.append((g["id"], g["start"][:10], hs, as_, lh, la))
            if sh == sa:
                c["line scores tied"] += 1
        print(lg, dict(sorted(c.items())))
        for b in bad:
            print("    e.g.", b)


if __name__ == "__main__":
    main()
