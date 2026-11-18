#!/bin/bash
# Week plan (TODO.md): E39 embeddings follow the download; reruns until every downloaded video is embedded.
cd "$(dirname "$0")/.."
LOG=results/queue_week1.log
while true; do
  uv run --extra light python scripts/e39_embed.py eupe_vitb16 >> $LOG 2>&1
  if grep -q "^done" /tmp/claude-501/fetch_other.log; then
    uv run --extra light python scripts/e39_embed.py eupe_vitb16 >> $LOG 2>&1
    echo "queue_week1 finished $(date)" >> $LOG
    break
  fi
  sleep 300
done
