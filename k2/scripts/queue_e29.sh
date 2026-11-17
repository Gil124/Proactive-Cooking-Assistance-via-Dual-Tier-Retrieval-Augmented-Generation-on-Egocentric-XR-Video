#!/bin/zsh
# E29: local reader (Qwen3.5 9B MLX 4-bit, thinking off) on runs DeepSeek already scored.
# Answers cached as {vid}.understanding.Lqwen359bmlx4bit.json; summaries understanding.L….json.
cd "$(dirname "$0")/.."
export K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit
for run in dev06b dev21n dev24b dev13 dev15b dev18g devall01; do
  echo "== $run $(date)"
  uv run k2 understand --run $run --workers 1 >> data/runs/e29.log 2>&1 || echo "FAILED $run"
done
echo "== done $(date)"
