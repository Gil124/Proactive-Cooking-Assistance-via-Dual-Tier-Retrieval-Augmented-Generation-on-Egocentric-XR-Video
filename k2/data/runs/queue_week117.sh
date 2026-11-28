#!/bin/zsh
# E189 (EXPERIMENTS.md): current vs cached prompt, 12 E187 videos, then score.
cd "$(dirname $0)/../.."
echo "== E189 $(date)"
for arm in current cached; do
  for v in $(uv run python -c "import json;print(' '.join(json.load(open('data/e185/e187_videos.json'))))" 2>/dev/null); do
    uv run python scripts/e189_prefix_cache.py look $arm $v 2>&1 | grep -v -i "redirect\|fetching\|loading weights" || { echo "FAILED $arm $v"; exit 1; }
  done
done
uv run python scripts/e189_prefix_cache.py score 2>&1 | grep -v -i "redirect\|loading weights"
echo "== done $(date)"
