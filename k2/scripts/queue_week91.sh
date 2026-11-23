#!/bin/zsh
# E152 (k2/EXPERIMENTS.md): *when* from the step's longest segment, with E125's onset look. One GPU job.
cd "$(dirname "$0")/.."
echo "== e152 longest segment onset look $(date)"
E125_SEG=longest uv run python scripts/e125_onset_look.py > data/runs/e152.log 2>&1 || { echo FAILED; exit 1; }
tail -4 data/runs/e152.log
echo "== done $(date)"
