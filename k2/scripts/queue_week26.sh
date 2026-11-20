#!/bin/bash
# E82 (k2/EXPERIMENTS.md): the 9B reader with one call per question type (K2_BYTYPE=1) on the prototype's memory and on
# the notes without the step log; paired bootstrap vs E81's one-question reads (one GPU job at a time).
cd "$(dirname "$0")/.."
for R in e76_plain_step e76_plain; do
  echo "== bytype ${R} $(date)"
  K2_BYTYPE=1 K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit uv run k2 understand --run ${R} --workers 1 \
    > data/runs/e82_${R}.log 2>&1 || { echo FAILED; exit 1; }
  sed -n 7p results/runs/${R}/understanding.Lqwen359bmlx4bity.md | cut -c1-200
done
E73_PAIRS=e82 uv run python scripts/e73_paired.py | tail -6
echo "== done $(date)"
