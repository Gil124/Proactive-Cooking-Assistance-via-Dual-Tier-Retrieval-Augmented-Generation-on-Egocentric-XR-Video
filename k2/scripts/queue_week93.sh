#!/bin/zsh
# E154 (k2/EXPERIMENTS.md): *when* where the log lacks the step: 5 retrieved windows, then the 4B looks. One GPU job.
cd "$(dirname "$0")/.."
echo "== e154 when, retrieved windows $(date)"
uv run python scripts/e154_when_retrieve.py > data/runs/e154.log 2>&1 || { echo FAILED; exit 1; }
tail -4 data/runs/e154.log
echo "== done $(date)"
