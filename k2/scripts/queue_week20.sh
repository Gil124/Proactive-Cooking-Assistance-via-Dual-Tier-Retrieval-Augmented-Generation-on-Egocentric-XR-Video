#!/bin/zsh
# Week queue 20 (k2/EXPERIMENTS.md E76): K2's observer with / without the tracker's step in its prompt at E66's schedule,
# then the step log, the local 9B reader on all four memories, and the paired bootstrap (one GPU job at a time).
cd "$(dirname "$0")/.."
for A in plain hint; do
  echo "== observe ${A} $(date)"
  uv run python scripts/e76_hint.py ${A} > data/runs/e76_${A}.log 2>&1 || { echo "FAILED ${A}"; exit 1; }
  uv run python scripts/e70_steps.py e76_${A} e76_${A}_step | tail -1
done
export K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit
for R in e76_plain_step e76_hint_step e76_plain e76_hint; do
  echo "== ${R} $(date)"
  uv run k2 understand --run ${R} --workers 1 > data/runs/${R}_u.log 2>&1 || echo "FAILED ${R}"
  sed -n 7p results/runs/${R}/understanding.Lqwen359bmlx4bit.md | cut -c1-120
done
E73_PAIRS=e76 uv run python scripts/e73_paired.py | tail -6
echo "== done $(date)"
