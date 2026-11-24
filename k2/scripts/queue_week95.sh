#!/bin/zsh
# E156 / E156b / E156c (k2/EXPERIMENTS.md): the error look on a retrieved window where the log lacks the step. One GPU job.
cd "$(dirname "$0")/.."
for P in 1 2 3; do
  echo "== e156 wording $P $(date)"
  E107_PROMPT=$P uv run python scripts/e156_error_retrieve.py > data/runs/e156_p$P.log 2>&1 || { echo FAILED; exit 1; }
  tail -2 data/runs/e156_p$P.log
done
echo "== done $(date)"
