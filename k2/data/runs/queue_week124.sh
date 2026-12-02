#!/bin/zsh
# E206 (EXPERIMENTS.md): one frame + verb definitions; all 39 dev videos; then score.
cd "$(dirname $0)/../.."
echo "== E206 $(date)"
V=$(uv run python -c "import sys;sys.path.insert(0,'scripts');from e185_hd_epic import videos;print(' '.join(videos()))" 2>/dev/null)
for v in ${=V}; do
  uv run python scripts/e206_one_frame_defs.py look $v > data/runs/e206_last.log 2>&1 || { echo "FAILED $v"; tail -5 data/runs/e206_last.log; exit 1; }
  grep looks data/runs/e206_last.log
done
uv run python scripts/e206_one_frame_defs.py score 2>&1 | grep -v -i "redirect\|loading weights"
echo "== done $(date)"
