#!/bin/zsh
# E197 (EXPERIMENTS.md): cached2 prompt, a look every 2 s, all 39 dev videos; then score.
cd "$(dirname $0)/../.."
echo "== E197 $(date)"
V=$(uv run python -c "import sys;sys.path.insert(0,'scripts');from e185_hd_epic import videos;print(' '.join(videos()))" 2>/dev/null)
for v in ${=V}; do
  uv run python scripts/e189_prefix_cache.py look cached2_2s $v > data/runs/e197_last.log 2>&1 || { echo "FAILED $v"; tail -5 data/runs/e197_last.log; exit 1; }
  grep looks data/runs/e197_last.log
done
uv run python scripts/e197_dense.py 2>&1 | grep -v -i "redirect\|loading weights"
echo "== done $(date)"
