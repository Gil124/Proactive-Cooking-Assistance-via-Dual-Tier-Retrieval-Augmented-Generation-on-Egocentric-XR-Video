#!/bin/zsh
# E95b (k2/EXPERIMENTS.md): E95's `now` instruction on a live-schedule memory it was not chosen on (e94_gate). One GPU job.
cd "$(dirname "$0")/.."
echo "== e94_gate K2_NOW=2 $(date)"
K2_SINGLE=1 K2_NOW=2 K2_READER=local:mlx-community/Qwen3.5-9B-MLX-4bit uv run k2 understand --run e94_gate --workers 1 \
  > data/runs/e95b_e94_gate.log 2>&1 || { echo FAILED; exit 1; }
E95_RUNS=e94_gate,e93_live uv run python scripts/e95_now.py | tail -8
echo "== done $(date)"
