#!/bin/bash
# E83 (k2/EXPERIMENTS.md): the 9B reader, one question per call (K2_SINGLE=1), on K2's notes without the step log;
# paired bootstrap of the step-log gain without the batch leak (one GPU job at a time).
cd "$(dirname "$0")/.."
echo "== single e76_plain $(date)"
K2_SINGLE=1 K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit uv run k2 understand --run e76_plain --workers 1 \
  > data/runs/e83_single.log 2>&1 || { echo FAILED; exit 1; }
sed -n 7p results/runs/e76_plain/understanding.Lqwen359bmlx4bits.md | cut -c1-200
E73_PAIRS=e83 uv run python scripts/e73_paired.py | tail -5
echo "== done $(date)"
