#!/bin/bash
# E79 (k2/EXPERIMENTS.md): the local 9B judges the smaller readers' `now` answers (and re-judges its own), then the paired
# bootstrap on the full understanding score (one GPU job at a time).
cd "$(dirname "$0")/.."
echo "== rejudge $(date)"
uv run python scripts/e79_rejudge.py e76_plain_step@qwen359bmlx4bit e76_plain_step@qwen354bmlx4bit \
  e76_plain_step@qwen352b4bit e76_plain@qwen354bmlx4bit 2>&1 | grep -v "^e76" || { echo FAILED; exit 1; }
E73_PAIRS=e79 uv run python scripts/e73_paired.py | tail -7
echo "== done $(date)"
