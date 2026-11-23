#!/bin/zsh
# E132 (k2/EXPERIMENTS.md): E125's onset look reaching back to s − 24 (8 windows, not 4). One GPU job.
cd "$(dirname "$0")/.."
echo "== e132 onset look, reach 24 s $(date)"
E125_BACK=24 uv run python scripts/e125_onset_look.py > data/runs/e132.log 2>&1 || { echo FAILED; exit 1; }
tail -3 data/runs/e132.log
echo "== done $(date)"
