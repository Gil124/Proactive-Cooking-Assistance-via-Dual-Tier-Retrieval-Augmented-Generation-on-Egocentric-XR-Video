#!/bin/zsh
# E133 (k2/EXPERIMENTS.md): *when* where the live log lacks the step: a 4B scan of the video. One GPU job (~45 min).
cd "$(dirname "$0")/.."
echo "== e133 when scan $(date)"
uv run python scripts/e133_when_scan.py > data/runs/e133.log 2>&1 || { echo FAILED; exit 1; }
tail -3 data/runs/e133.log
echo "== done $(date)"
