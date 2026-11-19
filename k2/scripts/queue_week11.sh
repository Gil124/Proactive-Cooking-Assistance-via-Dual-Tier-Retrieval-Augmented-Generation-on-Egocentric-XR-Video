#!/bin/zsh
# Week queue 11 (k2/EXPERIMENTS.md E61): observer alone, encoders alone, then both at once (deliberately together).
cd "$(dirname "$0")/.."
K2="uv run k2 run --model qwen35_4b_mlx4 --fps 4 --vlm-rate 0.25 --observe food_any --videos 16_3 --max-seconds 300"
echo "== observer alone $(date)"; eval "$K2 --run e61_alone" > data/runs/e61_alone.log 2>&1 || echo "FAILED alone"
echo "== encoders alone $(date)"; uv run python scripts/e61_share.py encoders alone > data/runs/e61_enc_alone.log 2>&1 || echo "FAILED enc"
echo "== both $(date)"
uv run python scripts/e61_share.py encoders shared > data/runs/e61_enc_shared.log 2>&1 &
eval "$K2 --run e61_shared" > data/runs/e61_shared.log 2>&1 || echo "FAILED shared"
wait
uv run python scripts/e61_share.py score
echo "== done $(date)"
