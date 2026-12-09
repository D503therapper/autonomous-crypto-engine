#!/bin/bash
# 12/9 daily studies - can the live watcher's checkout stall itself? A throwaway pair of repos (never this one):
# the watcher's grader leaves files dirty that it does not commit (it adds only its own paths); the hourly run then
# changes one of those same files on main; the watcher's next "git pull --rebase --autostash -X theirs" rebases fine
# and then fails to put the dirty file back. What state is the checkout left in - can it still commit / pull / push?
# usage: bash results/studies/daily_1209/stall_repro.sh <empty scratch dir>
set -u
D="$1"; rm -rf "$D"; mkdir -p "$D"; cd "$D" || exit 1
export GIT_CONFIG_GLOBAL=/dev/null GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t
git init -q --bare origin.git
git clone -q origin.git hourly 2>/dev/null; git clone -q origin.git watcher 2>/dev/null
cd hourly; printf '{\n "a": 1\n}\n' > side.json; printf '{\n "p": 1\n}\n' > picks.json; git add .; git commit -qm base; git push -q origin HEAD:main; cd ..
cd watcher; git pull -q origin main; git checkout -q -B main origin/main 2>/dev/null || git checkout -q -B main FETCH_HEAD; git branch -q --set-upstream-to=origin/main main 2>/dev/null
# the grader: writes a file it ships (picks.json) and one it never adds (side.json)
printf '{\n "p": 2\n}\n' > picks.json; printf '{\n "a": 2\n}\n' > side.json
git add picks.json; git commit -qm "results: 1 graded"
cd ../hourly; printf '{\n "a": 3\n}\n' > side.json; git commit -qam "sports hourly"; git push -q origin HEAD:main; cd ../watcher
echo "--- the watcher's pull (rebase + autostash, -X theirs)"
git pull -q --rebase --autostash -X theirs; echo "pull exit: $?"
echo "--- status after the pull"; git status --short
echo "--- unmerged files: $(git diff --name-only --diff-filter=U | tr '\n' ' ')"
echo "--- side.json now:"; cat side.json
echo "--- push the graded commit"; git push -q origin HEAD:main; echo "push exit: $?"
echo "--- the NEXT grade: commit + pull + push"
printf '{\n "p": 3\n}\n' > picks.json; git add picks.json; git commit -qm "results: next"; echo "commit exit: $?"
git pull -q --rebase --autostash -X theirs; echo "pull exit: $?"
git push -q origin HEAD:main; echo "push exit: $?"
echo "--- main's picks.json:"; git --git-dir=../origin.git show main:picks.json | tr -d '\n'; echo
echo "--- stash list: $(git stash list | wc -l) entries"
