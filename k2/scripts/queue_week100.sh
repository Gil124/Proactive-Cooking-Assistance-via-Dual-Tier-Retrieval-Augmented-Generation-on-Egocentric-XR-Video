#!/bin/zsh
# E166 / E166b / E166c (k2/EXPERIMENTS.md): the error look on the 12 s after the step. One GPU job.
cd "$(dirname "$0")/.."
for P in 1 2 3; do
  echo "== e166 wording $P $(date)"
  E107_PROMPT=$P uv run python scripts/e166_error_after.py > data/runs/e166_p$P.log 2>&1 || { echo FAILED; exit 1; }
  tail -2 data/runs/e166_p$P.log
done
echo "== done $(date)"
