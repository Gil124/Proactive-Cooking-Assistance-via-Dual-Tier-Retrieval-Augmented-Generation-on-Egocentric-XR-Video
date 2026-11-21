#!/bin/bash
# E88 (k2/EXPERIMENTS.md): the 9B, one question per call on the full log, `when` questions only, told never to answer
# "unknown" (K2_WHEN=1); dense memory with and without the step log; per-type bootstrap (when row) against E84.
cd "$(dirname "$0")/.."
for R in e70_dense_step dev38_clean; do
  echo "== when-guess ${R} $(date)"
  K2_SINGLE=1 K2_WHEN=1 K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit uv run k2 understand --run ${R} --workers 1 \
    > data/runs/e88_${R}.log 2>&1 || { echo FAILED; exit 1; }
done
uv run python scripts/e83_types.py e88_step e70_dense_step@qwen359bmlx4bitsw e70_dense_step@qwen359bmlx4bits | grep when
uv run python scripts/e83_types.py e88_plain dev38_clean@qwen359bmlx4bitsw dev38_clean@qwen359bmlx4bits | grep when
uv run python scripts/e83_types.py e88_gain e70_dense_step@qwen359bmlx4bitsw dev38_clean@qwen359bmlx4bitsw | grep when
echo "== done $(date)"
