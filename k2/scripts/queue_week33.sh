#!/bin/bash
# E89 (k2/EXPERIMENTS.md): the 9B, one question per call on the full log, `when` questions only, told never to answer
# "unknown" (K2_WHEN=1); sparse memory (K2 notes from the plain observer, E76) with and without the step log; per-type bootstrap (when row) against E81 / E83.
cd "$(dirname "$0")/.."
for R in e76_plain_step e76_plain; do
  echo "== when-guess ${R} $(date)"
  K2_SINGLE=1 K2_WHEN=1 K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit uv run k2 understand --run ${R} --workers 1 \
    > data/runs/e89_${R}.log 2>&1 || { echo FAILED; exit 1; }
done
uv run python scripts/e83_types.py e89_step e76_plain_step@qwen359bmlx4bitsw e76_plain_step@qwen359bmlx4bits | grep when
uv run python scripts/e83_types.py e89_plain e76_plain@qwen359bmlx4bitsw e76_plain@qwen359bmlx4bits | grep when
uv run python scripts/e83_types.py e89_gain e76_plain_step@qwen359bmlx4bitsw e76_plain@qwen359bmlx4bitsw | grep when
echo "== done $(date)"
