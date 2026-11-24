#!/bin/zsh
# E158 / E158b / E158c (k2/EXPERIMENTS.md): *order* where the log lacks a step, dated by retrieve-then-look. One GPU job.
cd "$(dirname "$0")/.."
for P in 1 2 3; do
  echo "== e158 wording $P $(date)"
  E133_PROMPT=$P uv run python scripts/e158_order_retrieve.py > data/runs/e158_p$P.log 2>&1 || { echo FAILED; exit 1; }
  tail -2 data/runs/e158_p$P.log
done
echo "== done $(date)"
