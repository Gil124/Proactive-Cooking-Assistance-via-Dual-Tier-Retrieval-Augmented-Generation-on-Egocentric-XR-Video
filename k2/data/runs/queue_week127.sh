#!/bin/zsh
# E209 (EXPERIMENTS.md): the 2B in K2's newest form, live; all 39 dev videos; then score.
cd "$(dirname $0)/../.."
echo "== E209 $(date)"
V=$(uv run python -c "import sys;sys.path.insert(0,'scripts');from e185_hd_epic import videos;print(' '.join(videos()))" 2>/dev/null)
for v in ${=V}; do
  uv run python scripts/e209_2b_live.py look $v qwen35_2b_mlx4 > data/runs/e209_last.log 2>&1 || { echo "FAILED $v"; tail -5 data/runs/e209_last.log; exit 1; }
  grep looks data/runs/e209_last.log
done
uv run python scripts/e209_2b_live.py score 2>&1 | grep -v -i "redirect\|loading weights"
echo "== done $(date)"
