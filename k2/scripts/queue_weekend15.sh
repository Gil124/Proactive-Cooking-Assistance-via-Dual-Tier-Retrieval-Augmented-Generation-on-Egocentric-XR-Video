#!/bin/zsh
# E34: food_any without anchoring (food_noanchor) vs dev38_clean; + identity for both. Waits for 3-14.
cd "$(dirname "$0")/.."
while pgrep -f "queue_weekend([3-9]|1[0-4])\.sh" > /dev/null; do sleep 60; done
R=dev34
echo "== run ${R} $(date)"
uv run k2 run --model qwen35_4b_mlx4 --fps 4 --vlm-rate 0.25 --observe food_noanchor --run ${R} \
  > data/runs/${R}.log 2>&1; echo "exit $?" >> data/runs/${R}.log
uv run k2 eval --run ${R} > data/runs/${R}.eval.log 2>&1
uv run python scripts/e31_recall.py dev38_clean:qwen35_4b_mlx4 "${R}:qwen35_4b_mlx4" > data/runs/e34_recall.log 2>&1
tail -2 data/runs/e34_recall.log
echo "== judge ${R} $(date)"
uv run python scripts/e20_note_truth.py --judge local:mlx-community/Qwen3.5-9B-MLX-4bit \
  --standard author --run ${R} > data/runs/e34_judge.log 2>&1 || echo "FAILED judge"
sed -n 5,8p data/runs/e34_judge.log
echo "== understand ${R} $(date)"
export K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit
uv run k2 understand --run ${R} --workers 1 > data/runs/e34_u.log 2>&1 || echo "FAILED u"
sed -n 7p results/runs/${R}/understanding.Lqwen359bmlx4bit.md | cut -c1-80
echo "== identity $(date)"
uv run python scripts/e30_identity.py dev21c dev38_clean ${R} > data/runs/e34_identity.log 2>&1 || echo "FAILED id"
tail -8 data/runs/e34_identity.log
echo "== done $(date)"
