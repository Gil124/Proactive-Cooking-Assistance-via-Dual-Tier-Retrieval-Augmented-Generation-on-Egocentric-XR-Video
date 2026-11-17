#!/bin/sh
# Overnight GPU queue, part 4 (2026-11-13). dev21 (E21 arm A, menu with states) is already
# running. Then arm B (dev21n, names-only menu, registry with colour veto + hands = none), the arm
# with less echo is read (2 passes; OpenRouter key has ~$4 left), dev26 (1 pass), dense01, and
# MiniCPM-V 4.7 1B on all of dev (E23 promotion; read after the monthly reset).
set -u
while pgrep -f "k2 run .*--run dev21$" > /dev/null; do sleep 60; done
echo "exit (run finished; queue part 3 parent stopped)" >> data/runs/dev21.log
uv run k2 eval --run dev21 > data/runs/dev21.eval.log 2>&1
uv run python scripts/e21_anchor_audit.py dev21 qwen35_4b_mlx4 > data/runs/dev21.audit.log 2>&1
R=dev21n
rm -rf data/runs/$R
uv run k2 run --model qwen35_4b_mlx4 --fps 4 --vlm-rate 0.25 --observe anchor_names --run $R \
  > data/runs/$R.log 2>&1; echo "exit $?" >> data/runs/$R.log
uv run k2 eval --run $R > data/runs/$R.eval.log 2>&1
uv run python scripts/e21_anchor_audit.py $R qwen35_4b_mlx4 > data/runs/$R.audit.log 2>&1
W=$(python3 -c "
import json
a=json.load(open('results/e21_anchor_dev21.json'))['frozen']
b=json.load(open('results/e21_anchor_dev21n.json'))['frozen']
print('dev21n' if b < a - 0.05 else 'dev21')" 2>/dev/null || echo dev21)
echo "E21 arm read: $W" > data/runs/e21_pick.log
uv run k2 understand --run $W --passes 2 > data/runs/$W.understand.log 2>&1; echo "exit $?" >> data/runs/$W.understand.log
R=dev26
rm -rf data/runs/$R
uv run k2 run --model qwen35_4b_mlx4 --fps 4 --vlm-rate 0.25 --observe kitchen --run $R \
  > data/runs/$R.log 2>&1; echo "exit $?" >> data/runs/$R.log
uv run k2 eval --run $R > data/runs/$R.eval.log 2>&1
uv run k2 understand --run $R --passes 1 > data/runs/$R.understand.log 2>&1; echo "exit $?" >> data/runs/$R.understand.log
R=dense01
uv run k2 run --model qwen35_4b_mlx4 --fps 4 --vlm-rate 1.0 --no-gate --run $R \
  > data/runs/$R.log 2>&1; echo "exit $?" >> data/runs/$R.log
R=dev23f
uv run k2 run --model minicpmv47_1b_mlx8 --fps 4 --vlm-rate 0.25 --run $R \
  > data/runs/$R.log 2>&1; echo "exit $?" >> data/runs/$R.log
