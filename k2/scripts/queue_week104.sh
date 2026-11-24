#!/bin/zsh
# E171 / E171b / E171c (k2/EXPERIMENTS.md): *when*: a rejected first segment → retrieve-then-look. One GPU job.
cd "$(dirname "$0")/.."
for P in 1 2 3; do
  echo "== e171 wording $P $(date)"
  E125_PROMPT=$P uv run python scripts/e171_when_reject_retrieve.py > data/runs/e171_p$P.log 2>&1 || { echo FAILED; exit 1; }
  tail -2 data/runs/e171_p$P.log
done
echo "== done $(date)"
