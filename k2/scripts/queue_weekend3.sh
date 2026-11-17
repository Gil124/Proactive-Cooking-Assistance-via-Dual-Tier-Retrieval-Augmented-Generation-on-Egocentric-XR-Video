#!/bin/zsh
# After queue_weekend2: local-reader understanding of the waiting runs and of E36 (claims memory).
cd "$(dirname "$0")/.."
while pgrep -f "queue_e29.sh|queue_weekend2.sh" > /dev/null; do sleep 60; done
export K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit
for run in dev24g dev24g_cl dev21c dev21c_cl dev23f dev26; do
  echo "== $run $(date)"
  uv run k2 understand --run $run --workers 1 --model qwen35_4b_mlx4 --model minicpmv47_1b_mlx8 >> data/runs/e36.log 2>&1 || echo "FAILED $run"
done
echo "== done $(date)"
