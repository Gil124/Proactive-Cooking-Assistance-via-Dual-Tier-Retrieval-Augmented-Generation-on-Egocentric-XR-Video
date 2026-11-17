#!/bin/zsh
# E32a: self-consistency filter on the claims memory (dev21c_cl2 / _cl3) — note precision by the
# local judge, paired with dev21c_cl (same segments). Waits for queue 7.
cd "$(dirname "$0")/.."
while pgrep -f "queue_weekend[3-7].sh" > /dev/null; do sleep 60; done
J=local:mlx-community/Qwen3.5-9B-MLX-4bit
for R in dev21c_cl2 dev21c_cl3; do
  echo "== judge $R $(date)"
  uv run python scripts/e20_note_truth.py --judge $J --standard author --run $R \
    > data/runs/e32_judge_$R.log 2>&1 || echo "FAILED judge $R"
done
echo "== done $(date)"
