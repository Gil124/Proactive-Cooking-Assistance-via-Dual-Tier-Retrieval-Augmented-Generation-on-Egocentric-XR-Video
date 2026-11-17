#!/bin/zsh
# E26 deciding half: note truth (local judge, author's standard) for dev26 (kitchen prompt) vs
# dev06b (same setting, default prompt). Waits for queue 6.
cd "$(dirname "$0")/.."
while pgrep -f "queue_weekend[3-6].sh" > /dev/null; do sleep 60; done
J=local:mlx-community/Qwen3.5-9B-MLX-4bit
for R in dev06b dev26; do
  echo "== judge $R $(date)"
  uv run python scripts/e20_note_truth.py --judge $J --standard author --run $R \
    > data/runs/e26_judge_$R.log 2>&1 || echo "FAILED judge $R"
done
echo "== done $(date)"
