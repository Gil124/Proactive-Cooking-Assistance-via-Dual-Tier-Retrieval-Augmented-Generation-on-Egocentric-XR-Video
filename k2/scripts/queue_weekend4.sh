#!/bin/zsh
# E33 known item list: anchor_names2 + the user's foods and tools (own ≈ 21–27, 60, all 114).
# Baseline: dev21c (same observer, no list). Then local-reader understanding and recall.
cd "$(dirname "$0")/.."
while pgrep -f "queue_e29.sh|queue_weekend2.sh|queue_weekend3.sh" > /dev/null; do sleep 60; done
for arm in own k60 k120; do
  R=dev33_$arm
  echo "== $R $(date)"
  uv run k2 run --model qwen35_4b_mlx4 --fps 4 --vlm-rate 0.25 --observe list_$arm --run $R \
    > data/runs/$R.log 2>&1; echo "exit $?" >> data/runs/$R.log
  uv run k2 eval --run $R > data/runs/$R.eval.log 2>&1
done
export K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit
for arm in own k60 k120; do
  uv run k2 understand --run dev33_$arm --workers 1 >> data/runs/e33.log 2>&1 || echo "FAILED u $arm"
done
uv run python scripts/e31_recall.py dev21c:qwen35_4b_mlx4 dev33_own:qwen35_4b_mlx4 \
  dev33_k60:qwen35_4b_mlx4 dev33_k120:qwen35_4b_mlx4 dev21c_cl:qwen35_4b_mlx4 > data/runs/e33_recall.log 2>&1
echo "== done $(date)"
