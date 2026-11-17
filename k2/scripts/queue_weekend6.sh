#!/bin/zsh
# E31 precision / E36 cost: local vision judge (validated on the author's 56 labels) per run,
# then per-run precision × recall (F1, F0.5). Waits for queues 3–5 (one GPU job at a time).
cd "$(dirname "$0")/.."
while pgrep -f "queue_weekend3.sh|queue_weekend4.sh|queue_weekend5.sh" > /dev/null; do sleep 60; done
J=local:mlx-community/Qwen3.5-9B-MLX-4bit
for R in dev21c dev21c_cl dev24g dev24g_cl dev33_own dev33_k60 dev33_k120 dev37a dev37c; do
  [ -d data/runs/$R ] || continue
  echo "== judge $R $(date)"
  uv run python scripts/e20_note_truth.py --judge $J --standard author --run $R \
    > data/runs/e31_judge_$R.log 2>&1 || echo "FAILED judge $R"
done
echo "== done $(date)"
