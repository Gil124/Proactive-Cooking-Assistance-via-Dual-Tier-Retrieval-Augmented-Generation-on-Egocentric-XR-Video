#!/bin/bash
# E80 (k2/EXPERIMENTS.md): the 4B reader with thinking on, on the prototype's memory; its `now` judged by the 9B (E79);
# paired bootstrap on the full and the objective score (one GPU job at a time).
cd "$(dirname "$0")/.."
echo "== 4B thinking $(date)"
K2_THINK=1 K2_READER=local:mlx-community/Qwen3.5-4B-MLX-4bit uv run k2 understand --run e76_plain_step --workers 1 \
  > data/runs/e80_think.log 2>&1 || { echo FAILED; exit 1; }
sed -n 7p results/runs/e76_plain_step/understanding.Lqwen354bmlx4bitt.md | cut -c1-160
echo "== rejudge $(date)"
uv run python scripts/e79_rejudge.py e76_plain_step@qwen354bmlx4bitt 2>&1 | grep "agrees" || { echo FAILED; exit 1; }
E73_PAIRS=e80 uv run python scripts/e73_paired.py | tail -5
E73_PAIRS=e80 E73_OBJ=1 uv run python scripts/e73_paired.py | tail -5
echo "== done $(date)"
