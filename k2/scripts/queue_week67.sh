#!/bin/zsh
# E127 (k2/EXPERIMENTS.md): E125's onset look under a third wording (E125_PROMPT=3). One GPU job.
cd "$(dirname "$0")/.."
echo "== e127 onset look, wording 3 $(date)"
E125_PROMPT=3 uv run python scripts/e125_onset_look.py > data/runs/e127.log 2>&1 || { echo FAILED; exit 1; }
tail -3 data/runs/e127.log
echo "== done $(date)"
