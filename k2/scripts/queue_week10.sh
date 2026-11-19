#!/bin/zsh
# Week queue 10 (k2/EXPERIMENTS.md E55): waits for E50's reader to exit (one GPU job at a time), then E55.
cd "$(dirname "$0")/.."
while pgrep -f "scripts/e50_none_filter.py" > /dev/null; do sleep 60; done
uv run python scripts/fusion/e55_verify.py > data/runs/e55.log 2>&1
