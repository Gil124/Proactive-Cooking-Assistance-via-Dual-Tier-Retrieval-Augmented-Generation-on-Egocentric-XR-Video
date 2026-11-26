#!/bin/zsh
# E182 (k2/EXPERIMENTS.md): observer models re-compared under the final K2 v3 setup (2B, Qwen3-VL 8B vs the 4B in dev38_clean).
cd "$(dirname "$0")/.."
R=e182_models
for M in qwen35_2b_mlx4 qwen3vl_8b_mlx4; do
  echo "== run ${M} $(date)"
  uv run k2 run --model ${M} --fps 4 --vlm-rate 0.25 --observe food_any --run ${R} --resume \
    > data/runs/${R}_${M}.log 2>&1 || { echo "FAILED run ${M}"; exit 1; }
done
uv run k2 eval --run ${R} > data/runs/${R}.eval.log 2>&1 || { echo "FAILED eval"; exit 1; }
echo "== understand $(date)"
K2_SINGLE=1 K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit uv run k2 understand --run ${R} --workers 1 \
  > data/runs/${R}_u.log 2>&1 || { echo "FAILED u"; exit 1; }
uv run python scripts/e182_models.py | tail -4
echo "== done $(date)"
