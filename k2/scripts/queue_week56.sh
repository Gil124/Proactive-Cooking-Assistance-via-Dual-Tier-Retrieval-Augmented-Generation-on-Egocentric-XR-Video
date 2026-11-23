#!/bin/zsh
# E114 (k2/EXPERIMENTS.md): when — choose among the fine log's segments of the step with a 4B look. One GPU job.
cd "$(dirname "$0")/.."
echo "== e114 $(date)"
uv run python scripts/e114_when_look.py > data/runs/e114.log 2>&1 || { echo FAILED; exit 1; }
tail -8 data/runs/e114.log
echo "== done $(date)"
