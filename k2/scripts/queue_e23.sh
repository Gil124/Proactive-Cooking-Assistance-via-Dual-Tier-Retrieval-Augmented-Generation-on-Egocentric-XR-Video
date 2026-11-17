#!/bin/sh
# E23 (EXPERIMENTS.md): light challengers screened on the author's 3 review videos, dev06b's
# arm-B setting, 2 reader passes. After scripts/queue_e22.sh: one GPU job at a time.
set -u
while pgrep -f "queue_e22.sh|queue_fixes_e15e_e18.sh" > /dev/null; do sleep 120; done
R=dev23
for M in qwen3vl_4b_mlx4 qwen3vl_2b_mlx4 lfm25vl_16b_mlx4 minicpmv47_1b_mlx8 smolvlm2_22b_mlx ministral3_3b_mlx4; do
  uv run k2 run --model $M --fps 4 --vlm-rate 0.25 --videos 22_137,16_44,22_26 --run $R \
    > data/runs/$R.$M.log 2>&1; echo "exit $?" >> data/runs/$R.$M.log
done
uv run k2 eval --run $R > data/runs/$R.eval.log 2>&1
uv run k2 understand --run $R --passes 2 > data/runs/$R.understand.log 2>&1; echo "exit $?" >> data/runs/$R.understand.log
