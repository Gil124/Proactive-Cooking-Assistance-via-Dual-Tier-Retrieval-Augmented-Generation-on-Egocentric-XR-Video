#!/bin/zsh
# E164 / E164b / E164c (k2/EXPERIMENTS.md): presence for the recipe's own steps the log lacks, by retrieve-then-look. One GPU job.
cd "$(dirname "$0")/.."
for P in 1 2 3; do
  echo "== e164 wording $P $(date)"
  E133_PROMPT=$P uv run python scripts/e164_presence_retrieve.py > data/runs/e164_p$P.log 2>&1 || { echo FAILED; exit 1; }
  tail -2 data/runs/e164_p$P.log
done
echo "== done $(date)"
