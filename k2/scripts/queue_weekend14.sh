#!/bin/zsh
# E37d: food_any observer with a 2x2 grid of moments t-3..t (grid4). Waits for queues 3-13.
cd "$(dirname "$0")/.."
while pgrep -f "queue_weekend([3-9]|1[0-3])\.sh" > /dev/null; do sleep 60; done
R=dev37d
echo "== smoke $(date)"
uv run k2 run --model qwen35_4b_mlx4 --fps 4 --vlm-rate 0.25 --observe grid4 \
  --run ${R}_smoke --videos 22_137 --max-seconds 30 > data/runs/${R}_smoke.log 2>&1
grep -q '"action"' data/runs/${R}_smoke/qwen35_4b_mlx4/22_137.jsonl || { echo "SMOKE FAILED"; exit 1; }
echo "== run ${R} $(date)"
uv run k2 run --model qwen35_4b_mlx4 --fps 4 --vlm-rate 0.25 --observe grid4 --run ${R} \
  > data/runs/${R}.log 2>&1; echo "exit $?" >> data/runs/${R}.log
uv run k2 eval --run ${R} > data/runs/${R}.eval.log 2>&1
uv run python scripts/e31_recall.py dev38_clean:qwen35_4b_mlx4 "${R}:qwen35_4b_mlx4" > data/runs/e37d_recall.log 2>&1
tail -2 data/runs/e37d_recall.log
echo "== judge ${R} $(date)"
uv run python scripts/e20_note_truth.py --judge local:mlx-community/Qwen3.5-9B-MLX-4bit \
  --standard author --run ${R} > data/runs/e37d_judge.log 2>&1 || echo "FAILED judge"
sed -n 5,8p data/runs/e37d_judge.log
echo "== understand ${R} $(date)"
export K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit
uv run k2 understand --run ${R} --workers 1 > data/runs/e37d_u.log 2>&1 || echo "FAILED u"
sed -n 7p results/runs/${R}/understanding.Lqwen359bmlx4bit.md | cut -c1-80
echo "== done $(date)"
