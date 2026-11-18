#!/bin/zsh
# Week plan: E44c (1) after FU10b frees the GPU: Qwen3.5 4B vision-tower features, then FU9 head and E44b (b').
cd "$(dirname "$0")/.."
while pgrep -f "queue_week3\.sh" > /dev/null; do sleep 60; done
echo "== E44c embed $(date)"
uv run python scripts/e44c_qwen_embed.py > data/runs/e44c_embed.log 2>&1 || { echo "FAILED embed"; tail -5 data/runs/e44c_embed.log; exit 1; }
tail -3 data/runs/e44c_embed.log
uv run python scripts/fusion/fu9_soft.py qwen35_4b_vis > data/runs/e44c_fu9.log 2>&1 || echo "FAILED fu9"
uv run python scripts/fusion/e44_retrieval.py qwen35_4b_vis > data/runs/e44c_ret.log 2>&1 || echo "FAILED ret"
uv run python scripts/fusion/fu9_soft.py qwen35_4b_vis post:data/e44_post/qwen35_4b_vis_b2 > data/runs/e44c_fu9_b2.log 2>&1 || echo "FAILED fu9 b2"
echo "== queue_week4 done $(date)"
