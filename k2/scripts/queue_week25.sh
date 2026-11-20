#!/bin/bash
# E81 (k2/EXPERIMENTS.md): the 9B reader asked one question per call (K2_SINGLE=1) on the prototype's memory, vs the
# batched read (all of a video's questions in one call); paired bootstrap (one GPU job at a time).
cd "$(dirname "$0")/.."
echo "== single $(date)"
K2_SINGLE=1 K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit uv run k2 understand --run e76_plain_step --workers 1 \
  > data/runs/e81_single.log 2>&1 || { echo FAILED; exit 1; }
sed -n 7p results/runs/e76_plain_step/understanding.Lqwen359bmlx4bits.md | cut -c1-200
echo "== bootstrap $(date)"
E73_PAIRS=e81 uv run python scripts/e73_paired.py | tail -4
echo "== done $(date)"
