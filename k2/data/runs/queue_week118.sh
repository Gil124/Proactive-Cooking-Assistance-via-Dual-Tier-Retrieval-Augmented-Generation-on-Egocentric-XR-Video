#!/bin/zsh
# E190 (EXPERIMENTS.md): current (extended to 39 videos) and cached2 on all 39 dev videos, then score.
cd "$(dirname $0)/../.."
echo "== E190 $(date)"
V=$(uv run python -c "import sys;sys.path.insert(0,'scripts');from e185_hd_epic import videos;print(' '.join(videos()))" 2>/dev/null)
for arm in cached2 current; do
  for v in ${=V}; do
    uv run python scripts/e189_prefix_cache.py look $arm $v > data/runs/e190_last.log 2>&1 || { echo "FAILED $arm $v"; tail -5 data/runs/e190_last.log; exit 1; }
    grep looks data/runs/e190_last.log
  done
done
uv run python scripts/e189_prefix_cache.py score190 2>&1 | grep -v -i "redirect\|loading weights"
echo "== done $(date)"
