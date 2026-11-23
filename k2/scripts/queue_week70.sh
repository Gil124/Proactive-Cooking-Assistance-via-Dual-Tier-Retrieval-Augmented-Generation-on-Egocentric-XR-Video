#!/bin/zsh
# E131 (k2/EXPERIMENTS.md): E129 under E121's wording (onsets reused). One GPU job.
cd "$(dirname "$0")/.."
echo "== e131 error look, moved window, wording 3 $(date)"
uv run python scripts/e131_error_onset_p3.py > data/runs/e131.log 2>&1 || { echo FAILED; exit 1; }
tail -3 data/runs/e131.log
echo "== done $(date)"
