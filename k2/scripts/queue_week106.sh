#!/bin/zsh
# E173 / E173b / E173c (k2/EXPERIMENTS.md): done vs annotated-missing recipe steps by first-token P(yes). One GPU job.
cd "$(dirname "$0")/.."
for P in 1 2 3; do
  echo "== e173 wording $P $(date)"
  E133_PROMPT=$P uv run python scripts/e173_missing_pyes.py > data/runs/e173_p$P.log 2>&1 || { echo FAILED; exit 1; }
  tail -2 data/runs/e173_p$P.log
done
echo "== done $(date)"
