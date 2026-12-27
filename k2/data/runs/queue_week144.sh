#!/bin/zsh
# E224 (EXPERIMENTS.md E224): 2-bit 27B observer, 120 s smoke with a speed gate, then the first 10 dev videos, then the score.
cd "$(dirname $0)/../.."
until grep -qE "^== done" data/runs/queue_week143.log; do sleep 60; done
V=$(uv run python -c "import sys;sys.path.insert(0,'scripts');from e185_hd_epic import videos;print(' '.join(videos()[:10]))" 2>/dev/null)
echo "== E224 smoke $(date)"
if uv run python scripts/e224_27b_observer.py look ${${=V}[1]} 120 > data/runs/e224_smoke.log 2>&1; then
  grep looks data/runs/e224_smoke.log
  echo "== E224 27B $(date)"
  ok=1
  for v in ${=V}; do
    uv run python scripts/e224_27b_observer.py look $v > data/runs/prog_last.log 2>&1 || { echo "FAILED E224 $v"; tail -5 data/runs/prog_last.log; ok=0; break; }
    grep looks data/runs/prog_last.log
  done
  [[ $ok == 1 ]] && uv run python scripts/e224_27b_observer.py score 2>&1 | grep -v -i "redirect\|loading weights"
else
  echo "FAILED E224 smoke or gate"; tail -5 data/runs/e224_smoke.log
fi
echo "== done $(date)"
