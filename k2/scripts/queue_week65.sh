#!/bin/zsh
# E125 (k2/EXPERIMENTS.md): *when*: a 4B look moves the step's onset back before the log's first segment. One GPU job.
cd "$(dirname "$0")/.."
echo "== e125 onset look $(date)"
uv run python scripts/e125_onset_look.py > data/runs/e125.log 2>&1 || { echo FAILED; exit 1; }
tail -3 data/runs/e125.log
echo "== done $(date)"
