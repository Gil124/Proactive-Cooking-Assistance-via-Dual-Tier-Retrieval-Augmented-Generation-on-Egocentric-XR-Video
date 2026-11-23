#!/bin/zsh
# E126 (k2/EXPERIMENTS.md): E125's onset look under a second wording (E125_PROMPT=2). One GPU job.
cd "$(dirname "$0")/.."
echo "== e126 onset look, wording 2 $(date)"
E125_PROMPT=2 uv run python scripts/e125_onset_look.py > data/runs/e126.log 2>&1 || { echo FAILED; exit 1; }
tail -3 data/runs/e126.log
echo "== done $(date)"
