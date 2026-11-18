#!/bin/zsh
# Week queue 7 (2026-11-18): E40b pan-region drift (one GPU job). Log: results/queue_week7.log
cd "$(dirname "$0")/.."
echo "== E40b extract $(date)" >> results/queue_week7.log
uv run python scripts/e40b_pan_drift.py > data/runs/e40b_extract.log 2>&1
grep "pan found" data/runs/e40b_extract.log >> results/queue_week7.log
uv run python scripts/e40b_pan_drift.py --score > data/runs/e40b_score.log 2>&1
echo "== queue_week7 done $(date)" >> results/queue_week7.log
