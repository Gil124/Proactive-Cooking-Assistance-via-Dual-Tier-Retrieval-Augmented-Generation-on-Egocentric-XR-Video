#!/bin/zsh
# E208 (EXPERIMENTS.md): a Hands line before the verb; all 39 dev videos; then score.
cd "$(dirname $0)/../.."
echo "== E208 $(date)"
V=$(uv run python -c "import sys;sys.path.insert(0,'scripts');from e185_hd_epic import videos;print(' '.join(videos()))" 2>/dev/null)
for v in ${=V}; do
  uv run python scripts/e208_hands_line.py look $v > data/runs/e208_last.log 2>&1 || { echo "FAILED $v"; tail -5 data/runs/e208_last.log; exit 1; }
  grep looks data/runs/e208_last.log
done
uv run python scripts/e208_hands_line.py score 2>&1 | grep -v -i "redirect\|loading weights"
echo "== done $(date)"
