#!/bin/zsh
# E130 (k2/EXPERIMENTS.md): E125's onset look on the centred (offline, no-lag) fine log: does the lag explain the gain? One GPU job.
cd "$(dirname "$0")/.."
echo "== e130 onset look, centred log $(date)"
E125_LOG=centred uv run python scripts/e125_onset_look.py > data/runs/e130.log 2>&1 || { echo FAILED; exit 1; }
tail -3 data/runs/e130.log
echo "== done $(date)"
