#!/bin/bash
# E85 (k2/EXPERIMENTS.md): the 9B reader, one question per call, reading only the dual-tier retrieval of the log
# (K2_RETRIEVE=1: every STEP line + K2 notes near the question's times or matching its quoted steps); dense memory with
# and without the step log; paired bootstrap against E84's full-log reads (one GPU job at a time).
cd "$(dirname "$0")/.."
for R in e70_dense_step dev38_clean; do
  echo "== retrieve ${R} $(date)"
  K2_SINGLE=1 K2_RETRIEVE=1 K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit uv run k2 understand --run ${R} --workers 1 \
    > data/runs/e85_${R}.log 2>&1 || { echo FAILED; exit 1; }
  sed -n 7p results/runs/${R}/understanding.Lqwen359bmlx4bitsr.md | cut -c1-200
done
E73_PAIRS=e85 uv run python scripts/e73_paired.py | tail -6
uv run python scripts/e83_types.py e85 e70_dense_step@qwen359bmlx4bitsr e70_dense_step@qwen359bmlx4bits | tail -7
echo "== done $(date)"
