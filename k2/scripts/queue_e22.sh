#!/bin/sh
# E22 (EXPERIMENTS.md): Qwen3-VL 8B MLX in dev06b's arm-B setting. Waits for
# scripts/queue_fixes_e15e_e18.sh: one GPU job at a time.
set -u
while pgrep -f queue_fixes_e15e_e18.sh > /dev/null || pgrep -f queue_after_e14.sh > /dev/null; do sleep 120; done
R=dev22
uv run k2 run --model qwen3vl_8b_mlx4 --fps 4 --vlm-rate 0.25 --run $R > data/runs/$R.log 2>&1; echo "exit $?" >> data/runs/$R.log
uv run k2 eval --run $R > data/runs/$R.eval.log 2>&1
uv run k2 understand --run $R --passes 3 > data/runs/$R.understand.log 2>&1; echo "exit $?" >> data/runs/$R.understand.log
