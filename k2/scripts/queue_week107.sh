#!/bin/zsh
# FU16 / FU16b / FU16c (k2/EXPERIMENTS.md): FU13's omission-alert look by first-token P(yes), held-out threshold. One GPU job.
cd "$(dirname "$0")/.."
for P in 1 2 3; do
  echo "== fu16 wording $P $(date)"
  E125_PROMPT=$P uv run python scripts/fusion/fu16_alert_pyes.py > data/runs/fu16_p$P.log 2>&1 || { echo FAILED; exit 1; }
  tail -2 data/runs/fu16_p$P.log
done
echo "== done $(date)"
