#!/bin/zsh
# E38: verb_list with a food line not limited to the pan or bowl (food_any). Waits for queues 3-11.
cd "$(dirname "$0")/.."
while pgrep -f "queue_weekend(3|4|5|6|7|8|9|10|11)\.sh" > /dev/null; do sleep 60; done
R=dev38
echo "== run ${R} $(date)"
uv run k2 run --model qwen35_4b_mlx4 --fps 4 --vlm-rate 0.25 --observe food_any --run ${R} \
  > data/runs/${R}.log 2>&1; echo "exit $?" >> data/runs/${R}.log
uv run k2 eval --run ${R} > data/runs/${R}.eval.log 2>&1
uv run python scripts/e31_recall.py dev37a_cl1:qwen35_4b_mlx4 "${R}:qwen35_4b_mlx4" > data/runs/e38_recall.log 2>&1
tail -3 data/runs/e38_recall.log
echo "== judge ${R} $(date)"
uv run python scripts/e20_note_truth.py --judge local:mlx-community/Qwen3.5-9B-MLX-4bit \
  --standard author --run ${R} > data/runs/e38_judge.log 2>&1 || echo "FAILED judge"
sed -n 5,12p data/runs/e38_judge.log
echo "== understand ${R} $(date)"
export K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit
uv run k2 understand --run ${R} --workers 1 > data/runs/e38_u.log 2>&1 || echo "FAILED u"
echo "== done $(date)"
