"""12/10 daily studies (the 12/9 script, the night of 12/9; re-run 12/11 for the night of 12/10) - the live watcher's own job logs for a night (GitHub Actions, sports-live): the grading events
only, per job, next to the 'results' commits that reached main in the same hours. A grader that ends inside ~2 minutes
and lands no commit = the checkout is frozen (stall_repro.sh shows how).
python results/studies/daily_1211/watch_log.py <dir with the downloaded job logs (*.txt)>"""
import glob
import os
import re
import subprocess
import sys

KEEP = ("watch starting", "grading in the background", "games ended: grading", "settled ", "watchdog",
        "should be over", "grader stuck", "quick grade failed", "SHIP FAILED", "checkout was stuck")


def main():
    d = sys.argv[1]
    for f in sorted(glob.glob(os.path.join(d, "*.txt"))):
        graders = settled = 0
        lines, last = [], None
        for ln in open(f, encoding="utf-8", errors="replace"):
            body = ln[29:].rstrip() if len(ln) > 29 else ""
            if not any(k in body for k in KEEP) or "\x1b" in body:
                continue
            body = re.sub(r"^\d\d:\d\d:\d\d ", "", body)
            row = f"  {ln[11:19]} {body[:150]}"
            if body != last:
                lines.append(row)
            last = body
            graders += "grading in the background" in body
            settled += body.startswith("settled ")
        print(f"== job log {os.path.basename(f)}: {graders} graders started, {settled} picks settled")
        print("\n".join(lines))
    out = subprocess.run(["git", "log", "--since=2026-12-11T00:30Z", "--until=2026-12-11T06:30Z", "--format=%cI %s"],
                         capture_output=True, text=True).stdout
    print("\n== commits that reached main 00:30-06:30 UTC (the watcher's 'results', the hourly 'sports')")
    for ln in sorted(out.splitlines()):
        if "results" in ln or " sports 2026" in ln or "Grading" in ln:
            print("  ", ln[11:19], ln[26:110])


if __name__ == "__main__":
    main()
