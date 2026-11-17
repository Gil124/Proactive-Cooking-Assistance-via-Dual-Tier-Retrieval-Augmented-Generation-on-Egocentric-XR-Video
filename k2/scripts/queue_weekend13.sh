#!/bin/zsh
# E38b: dev38 memory with the registry pointer stripped from the food line (memory._clean). Waits for 3-12.
cd "$(dirname "$0")/.."
while pgrep -f "queue_weekend([3-9]|1[0-2])\.sh" > /dev/null; do sleep 60; done
R=dev38_clean
uv run python scripts/e31_recall.py dev38:qwen35_4b_mlx4 "${R}:qwen35_4b_mlx4" > data/runs/e38b_recall.log 2>&1
tail -2 data/runs/e38b_recall.log
echo "== understand ${R} $(date)"
export K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit
uv run k2 understand --run ${R} --workers 1 > data/runs/e38b_u.log 2>&1 || echo "FAILED u"
sed -n 7p results/runs/${R}/understanding.Lqwen359bmlx4bit.md | cut -c1-80
echo "== judge ${R} $(date)"
uv run python scripts/e20_note_truth.py --judge local:mlx-community/Qwen3.5-9B-MLX-4bit \
  --standard author --run ${R} > data/runs/e38b_judge.log 2>&1 || echo "FAILED judge"
sed -n 5,8p data/runs/e38b_judge.log
echo "== done $(date)"
