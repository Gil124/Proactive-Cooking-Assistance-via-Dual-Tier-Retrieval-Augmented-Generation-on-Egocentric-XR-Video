#!/bin/zsh
# E129 (k2/EXPERIMENTS.md): the live error look over the log's segment with its start moved back by E125's onset look. One GPU job.
cd "$(dirname "$0")/.."
echo "== e129 error look, moved window $(date)"
uv run python scripts/e129_error_onset.py > data/runs/e129.log 2>&1 || { echo FAILED; exit 1; }
tail -3 data/runs/e129.log
echo "== done $(date)"
