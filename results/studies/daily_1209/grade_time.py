"""12/9 daily studies - did last night's two grading fixes hold live?
(1) GRADES FIRST (sports.grades_first / sports_live._ship, the 04:37 UTC commit): for every pick / early play of the
    12/8 Pacific day - the game's final stamp in the game file against the first commit on main whose picks.json /
    early.json carries the grade (the commit's time and subject).
(2) THE TIED-FINAL SOURCE FIX (sports_data.TIE_SRC_FROM): every hockey game of the night - its stored score against its
    line scores, whether it went past regulation, and any "TIED FINAL AT THE FEED" line in the run logs of the night's
    commits.
Read-only (git show / git log on this checkout).
python results/studies/daily_1209/grade_time.py"""
import json
import subprocess
import sys

sys.path.insert(0, ".")
import sports_http  # noqa: E402
sports_http.ON[0] = False
import sports_data as sd   # noqa: E402

FA = json.load(open("data/sports/final_at.json"))
DAY = "2026-12-08"
SINCE, UNTIL = "2026-12-08T16:00Z", "2026-12-09T16:00Z"


def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True).stdout


def commits(path):
    out = git("log", "--reverse", f"--since={SINCE}", f"--until={UNTIL}", "--format=%H|%cI|%s", "--", path)
    return [ln.split("|", 2) for ln in out.splitlines() if ln]


def first_graded(path, find):
    for h, at, subj in commits(path):
        try:
            doc = json.loads(git("show", f"{h}:{path}"))
        except ValueError:
            continue
        r = find(doc)
        if r:
            return at, subj, r
    return None


def main():
    games = sd.load_games()
    picks = [r for r in json.load(open("data/sports/picks.json")) if r.get("date") == DAY]
    print("== (1) GRADES FIRST - the game's final stamp against the first commit that carries the grade")
    for r in picks:
        leg = r["legs"][0]
        g = games.get(leg["game_id"]) or {}

        def find(doc, gid=leg["game_id"], side=leg["side"]):
            for x in doc:
                if x.get("date") == DAY and x["legs"][0].get("game_id") == gid and x["legs"][0].get("side") == side \
                        and x.get("status") in ("won", "lost", "push"):
                    return x["status"]
            return None
        fg = first_graded("data/sports/picks.json", find)
        print(f"  {leg['team']} {leg['odds']}: game start {g.get('start')} final_at {FA.get(g.get('id'))} "
              f"score {g.get('away_score')}-{g.get('home_score')} | first graded commit: {fg}")
    e = json.load(open("data/sports/early.json"))
    for r in e["picks"]:
        if "2026-12-09T00" <= str(r.get("start", "")) < "2026-12-09T12":
            g = games.get(r.get("game_id")) or {}

            def find(doc, gid=r.get("game_id"), spot=r.get("spot")):
                for x in doc.get("picks", []):
                    if x.get("game_id") == gid and x.get("spot") == spot and x.get("result") in ("won", "lost", "push"):
                        return x["result"]
                return None
            fg = first_graded("data/sports/early.json", find)
            print(f"  EARLY {r.get('team')} {r.get('odds')}: game start {g.get('start')} final_at {FA.get(g.get('id'))} "
                  f"score {g.get('away_score')}-{g.get('home_score')} | first graded commit: {fg}")
    print("\n== (2) THE TIED-FINAL SOURCE FIX - the night's hockey games")
    n = tied = 0
    for k, g in sorted(games.items(), key=lambda kv: kv[1].get("start") or ""):
        if g.get("league") != "nhl" or not ("2026-12-08T16" <= (g.get("start") or "") < "2026-12-09T16"):
            continue
        n += 1
        lh = [int(v) for v in str(g.get("ls_home") or "").split(",") if v.strip().lstrip("-").isdigit()]
        la = [int(v) for v in str(g.get("ls_away") or "").split(",") if v.strip().lstrip("-").isdigit()]
        t = g.get("status") == "final" and g.get("home_score") == g.get("away_score")
        tied += t
        print(f"  {g.get('away_name')} {g.get('away_score')} @ {g.get('home_name')} {g.get('home_score')} {g.get('status')} "
              f"final_at {FA.get(g.get('id'))} | line scores {g.get('ls_away')} / {g.get('ls_home')} | sums {sum(la)}-{sum(lh)} "
              f"| periods {len(lh)}{' PAST REGULATION' if len(lh) > 3 else ''}{' ** TIED FINAL **' if t else ''}")
    print(f"  hockey games {n}, tied finals on file {tied}")
    hits = 0
    for h, at, subj in commits("data/sports/run.log"):
        log = git("show", f"{h}:data/sports/run.log")
        for ln in log.splitlines():
            if "TIED FINAL" in ln:
                hits += 1
                print("   run.log", at, subj, "|", ln[:300])
    print(f"  'TIED FINAL AT THE FEED' lines in the night's run logs: {hits} (commits read: {len(commits('data/sports/run.log'))})")
    for fn in ("data/sports/live_run.log", "data/sports/quick_run.log", "data/sports/results_run.log"):
        try:
            txt = open(fn).read()
            print("  ", fn, "TIED FINAL lines:", txt.count("TIED FINAL"))
        except OSError:
            pass


if __name__ == "__main__":
    main()
