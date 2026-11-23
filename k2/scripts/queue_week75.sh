#!/bin/zsh
# E140 (k2/EXPERIMENTS.md): the live error look over all of the step's segments in the log. One GPU job.
cd "$(dirname "$0")/.."
echo "== e140 error look, all segments $(date)"
uv run python scripts/e140_error_allsegs.py > data/runs/e140.log 2>&1 || { echo FAILED; exit 1; }
tail -3 data/runs/e140.log
echo "== done $(date)"
