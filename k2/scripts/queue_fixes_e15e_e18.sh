#!/bin/sh
# Re-runs after the loader / retrieval fixes of 2026-11-12 (EXPERIMENTS.md E15e run 2, E18s, E19).
# Waits for scripts/queue_after_e14.sh (E18g) to finish: one GPU job at a time.
set -u
until grep -q "^exit" data/runs/dev18g.understand.log 2>/dev/null; do sleep 120; done
# E18s run 1 crashed before writing look lines; its score was dev06b re-read. Drop it, redo.
mkdir -p data/runs/invalid && mv data/runs/dev18s data/runs/invalid/dev18s_run1
mv data/runs/e18s.log data/runs/invalid/e18s_run1.log
mv data/runs/dev18s.understand.log data/runs/invalid/dev18s_run1.understand.log
uv run --extra light --extra mlx python scripts/e18_look_again.py --arm s > data/runs/e18s.log 2>&1
echo "exit $?" >> data/runs/e18s.log
K2_READER_LOG=look uv run k2 understand --run dev18s --passes 3 > data/runs/dev18s.understand.log 2>&1
echo "exit $?" >> data/runs/dev18s.understand.log
uv run --extra light python scripts/e15e_light_models.py --uniform --only clip_l14 --only siglip2_so400m \
  --only dinov2_l14 --only eupe_vits16 --only eupe_vitb16 --only cradio4_so400m --only vjepa21_vitl \
  > data/runs/e15e_1fps.log 2>&1; echo "exit $?" >> data/runs/e15e_1fps.log
uv run --extra light python scripts/e19_cpu_cost.py > results/e19_cpu_cost.md 2>data/runs/e19.err; echo "exit $?" >> data/runs/e19.err
