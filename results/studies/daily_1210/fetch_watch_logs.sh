#!/bin/bash
# 12/10 daily studies - the live watcher's own job logs for the night of 12/9 (GitHub Actions, sports-live):
# every run created 00:40-06:10 UTC on 12/10, one log file a job. Read-only (gh api).
#   bash results/studies/daily_1210/fetch_watch_logs.sh <out dir>
set -u
OUT="$1"
REPO="D503therapper/autonomous-crypto-engine"
mkdir -p "$OUT"
gh api "repos/$REPO/actions/workflows/sports-live.yml/runs?per_page=60&created=2026-12-10T00:40:00Z..2026-12-10T06:10:00Z" \
  --jq '.workflow_runs[] | [.id, .created_at, .updated_at, .conclusion] | @tsv' | sort -k2 > "$OUT/runs.tsv"
while IFS=$'\t' read -r id created updated concl; do
  for job in $(gh api "repos/$REPO/actions/runs/$id/jobs" --jq '.jobs[].id'); do
    f="$OUT/$(echo "$created" | tr -d ':-')_${job}.txt"
    [ -s "$f" ] || gh api "repos/$REPO/actions/jobs/$job/logs" > "$f" 2>/dev/null
    echo "$created $updated $concl job $job $(wc -l < "$f") lines"
  done
done < "$OUT/runs.tsv"
