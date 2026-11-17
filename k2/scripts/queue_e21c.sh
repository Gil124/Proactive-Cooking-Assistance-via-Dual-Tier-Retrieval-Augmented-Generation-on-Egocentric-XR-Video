#!/bin/sh
# E21c (2026-11-13): after queue part 4. Arm B + revive + strict storage links; no API (counts +
# audit page). Memory now built with the 3 s merge rule (E24 adopted).
set -u
while pgrep -f "queue_overnight4.sh" > /dev/null; do sleep 120; done
R=dev21c
rm -rf data/runs/$R
uv run k2 run --model qwen35_4b_mlx4 --fps 4 --vlm-rate 0.25 --observe anchor_names2 --run $R \
  > data/runs/$R.log 2>&1; echo "exit $?" >> data/runs/$R.log
uv run k2 eval --run $R > data/runs/$R.eval.log 2>&1
uv run python scripts/e21_anchor_audit.py $R qwen35_4b_mlx4 > data/runs/$R.audit.log 2>&1
