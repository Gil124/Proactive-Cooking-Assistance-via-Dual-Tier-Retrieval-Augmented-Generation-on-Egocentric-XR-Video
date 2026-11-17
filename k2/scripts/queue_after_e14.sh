#!/bin/sh
# Runs after scripts/run_e13_e14.sh (one GPU job at a time): 3-pass scoring of E13/E14/E14c,
# then E15e, E19, E18. EXPERIMENTS.md E13-E19.
set -u
until grep -q "^exit" data/runs/dev14c.understand.log 2>/dev/null; do sleep 120; done
for R in dev13 dev14 dev14c; do
  uv run k2 understand --run "$R" --passes 3 > "data/runs/$R.understand3.log" 2>&1
  echo "exit $?" >> "data/runs/$R.understand3.log"
done
uv sync --inexact --extra mlx --extra light > data/runs/sync_light.log 2>&1
uv run --extra light python scripts/e15e_light_models.py > data/runs/e15e.log 2>&1; echo "exit $?" >> data/runs/e15e.log
uv run --extra light python scripts/e19_cpu_cost.py > results/e19_cpu_cost.md 2>data/runs/e19.err; echo "exit $?" >> data/runs/e19.err
for A in s g; do
  uv run --extra light --extra mlx python scripts/e18_look_again.py --arm $A > "data/runs/e18$A.log" 2>&1
  echo "exit $?" >> "data/runs/e18$A.log"
  K2_READER_LOG=look uv run k2 understand --run "dev18$A" --passes 3 > "data/runs/dev18$A.understand.log" 2>&1
  echo "exit $?" >> "data/runs/dev18$A.understand.log"
done
