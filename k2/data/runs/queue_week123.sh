#!/bin/zsh
# E205 (EXPERIMENTS.md): two rewordings of E204's motion-verb definitions; all 39 dev videos each; then score.
cd "$(dirname $0)/../.."
echo "== E205 $(date)"
V=$(uv run python -c "import sys;sys.path.insert(0,'scripts');from e185_hd_epic import videos;print(' '.join(videos()))" 2>/dev/null)
for k in A B; do
  for v in ${=V}; do
    uv run python scripts/e205_rewordings.py look $k $v > data/runs/e205_last.log 2>&1 || { echo "FAILED $k $v"; tail -5 data/runs/e205_last.log; exit 1; }
    echo -n "$k "; grep looks data/runs/e205_last.log
  done
done
uv run python scripts/e205_rewordings.py score 2>&1 | grep -v -i "redirect\|loading weights"
echo "== done $(date)"
