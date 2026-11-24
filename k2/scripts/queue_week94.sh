#!/bin/zsh
# E154b / E154c (k2/EXPERIMENTS.md): E154 under E126's and E127's wordings (counted only if E154 meets its rule). One GPU job.
cd "$(dirname "$0")/.."
echo "== e154b wording 2 $(date)"
E133_PROMPT=2 uv run python scripts/e154_when_retrieve.py > data/runs/e154b.log 2>&1 || { echo FAILED; exit 1; }
tail -2 data/runs/e154b.log
echo "== e154c wording 3 $(date)"
E133_PROMPT=3 uv run python scripts/e154_when_retrieve.py > data/runs/e154c.log 2>&1 || { echo FAILED; exit 1; }
tail -2 data/runs/e154c.log
echo "== done $(date)"
