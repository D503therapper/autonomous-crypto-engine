#!/bin/bash
# 12/10 daily studies - how long does the watcher's own pull take on the kind of checkout the job has?
# actions/checkout@v4 makes a depth-1 clone; the watcher then runs "git pull --rebase --autostash -X theirs" with a
# 60-second limit (sports_live._git). This times that pull on a throwaway depth-1 clone made N commits behind main.
# Read-only against the remote (a clone and a fetch); nothing is pushed.
# With a third argument "main" the pull names the one branch it needs ("git pull ... origin main") - the fix.
#   bash results/studies/daily_1210/shallow_pull_time.sh <scratch dir> [commits behind, default 40] [main]
set -u
DIR="$1"; BEHIND="${2:-40}"; ONLY="${3:-}"
URL=$(git remote get-url origin)
rm -rf "$DIR"; mkdir -p "$DIR"
cd "$DIR" || exit 1
t0=$(date +%s)
git clone -q --depth $((BEHIND + 1)) -b main "$URL" full 2>&1 | tail -2
OLD=$(git -C full rev-parse "HEAD~$BEHIND")
echo "a depth-$((BEHIND + 1)) clone took $(( $(date +%s) - t0 ))s; the commit $BEHIND behind main is $OLD"
# the job's checkout: a depth-1 clone AT that older commit (what actions/checkout leaves for a queued run)
mkdir shallow && cd shallow || exit 1
git init -q . && git remote add origin "$URL"
t0=$(date +%s)
git fetch -q --depth 1 origin "$OLD" 2>&1 | tail -2
git checkout -q -B main FETCH_HEAD
git branch -q --set-upstream-to=origin/main main 2>/dev/null || git config branch.main.remote origin && git config branch.main.merge refs/heads/main
echo "the depth-1 checkout took $(( $(date +%s) - t0 ))s"
t0=$(date +%s)
if [ "$ONLY" = "main" ]; then
  timeout 600 git pull -q --rebase --autostash -X theirs origin main 2>&1 | tail -3
  echo "the pull that names its branch (origin main), $BEHIND commits behind on a depth-1 checkout: $(( $(date +%s) - t0 ))s"
else
  timeout 600 git pull -q --rebase --autostash -X theirs 2>&1 | tail -3
  echo "the watcher's pull, $BEHIND commits behind on a depth-1 checkout: $(( $(date +%s) - t0 ))s (the watcher's limit is 60s)"
fi
echo "branches fetched: $(git branch -r | wc -l)"
git log --oneline | wc -l
du -sh .git | cut -f1
