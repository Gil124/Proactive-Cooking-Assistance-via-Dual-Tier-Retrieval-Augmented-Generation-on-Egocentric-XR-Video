#!/bin/zsh
# E170 / E170b / E170c (k2/EXPERIMENTS.md): *when*: the first segment checked by a look, else the next. One GPU job.
cd "$(dirname "$0")/.."
for P in 1 2 3; do
  echo "== e170 wording $P $(date)"
  E125_PROMPT=$P uv run python scripts/e170_when_verify.py > data/runs/e170_p$P.log 2>&1 || { echo FAILED; exit 1; }
  tail -2 data/runs/e170_p$P.log
done
echo "== done $(date)"
