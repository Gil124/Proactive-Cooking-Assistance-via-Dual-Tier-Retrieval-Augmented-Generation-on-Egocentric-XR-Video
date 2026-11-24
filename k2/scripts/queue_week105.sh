#!/bin/zsh
# E172 / E172b / E172c (k2/EXPERIMENTS.md): the error look scored by first-token P(yes), held-out threshold. One GPU job.
cd "$(dirname "$0")/.."
for P in 1 2 3; do
  echo "== e172 wording $P $(date)"
  E107_PROMPT=$P uv run python scripts/e172_error_pyes.py > data/runs/e172_p$P.log 2>&1 || { echo FAILED; exit 1; }
  tail -2 data/runs/e172_p$P.log
done
echo "== done $(date)"
