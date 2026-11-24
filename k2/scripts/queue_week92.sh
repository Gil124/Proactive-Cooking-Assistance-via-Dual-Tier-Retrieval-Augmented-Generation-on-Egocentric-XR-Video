#!/bin/zsh
# E153 (k2/EXPERIMENTS.md): the error look over the step's longest segment. One GPU job.
cd "$(dirname "$0")/.."
echo "== e153 error look, longest segment $(date)"
uv run python scripts/e153_error_longest.py > data/runs/e153.log 2>&1 || { echo FAILED; exit 1; }
tail -4 data/runs/e153.log
echo "== done $(date)"
