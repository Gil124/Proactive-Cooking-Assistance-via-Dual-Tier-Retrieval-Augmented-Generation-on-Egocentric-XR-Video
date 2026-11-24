#!/bin/zsh
# E168 / E168b / E168c (k2/EXPERIMENTS.md): retrieved looks on the 18 annotated missing steps vs E164's done steps. One GPU job.
cd "$(dirname "$0")/.."
for P in 1 2 3; do
  echo "== e168 wording $P $(date)"
  E133_PROMPT=$P uv run python scripts/e168_missing_probe.py > data/runs/e168_p$P.log 2>&1 || { echo FAILED; exit 1; }
  tail -2 data/runs/e168_p$P.log
done
echo "== done $(date)"
