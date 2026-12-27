#!/bin/zsh
# E224 resumed (EXPERIMENTS.md E224): the rest of the 10 videos, each look saved, up to 20 restarts, then the score. GPU ≈ 15 h.
cd "$(dirname $0)/../.."
until grep -qE "^== done" data/runs/queue_week145.log; do sleep 60; done
V=$(uv run python -c "import sys;sys.path.insert(0,'scripts');from e185_hd_epic import videos;print(' '.join(videos()[:10]))" 2>/dev/null)
echo "== E224 resumed $(date)"
n=0 ok=1
for v in ${=V}; do
  until uv run python scripts/e224_27b_observer.py look $v > data/runs/prog_last.log 2>&1; do
    n=$((n + 1)); echo "restart $n in $v: $(tail -1 data/runs/prog_last.log | cut -c1-120)"
    [[ $n -ge 20 ]] && { ok=0; break 2; }
    sleep 30
  done
  grep looks data/runs/prog_last.log
done
if [[ $ok == 1 ]]; then
  uv run python scripts/e224_27b_observer.py score 2>&1 | grep -v -i "redirect\|loading weights"
else
  echo "FAILED E224: restarts used up"
fi
echo "== done $(date)"
