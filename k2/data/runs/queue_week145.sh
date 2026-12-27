#!/bin/zsh
# E226 (EXPERIMENTS.md E226): 4B + V-JEPA 2 live, 120 s smoke, then all 39 dev videos, then the score. GPU ≈ 13 h.
cd "$(dirname $0)/../.."
until grep -qE "^== done" data/runs/queue_week144.log; do sleep 60; done
V=$(uv run python -c "import sys;sys.path.insert(0,'scripts');from e185_hd_epic import videos;print(' '.join(videos()))" 2>/dev/null)
echo "== E226 smoke $(date)"
if uv run python scripts/e226_live_vjepa.py look ${${=V}[1]} 120 > data/runs/e226_smoke.log 2>&1; then
  grep looks data/runs/e226_smoke.log
  echo "== E226 live $(date)"
  ok=1
  for v in ${=V}; do
    uv run python scripts/e226_live_vjepa.py look $v > data/runs/prog_last.log 2>&1 || { echo "FAILED E226 $v"; tail -5 data/runs/prog_last.log; ok=0; break; }
    grep looks data/runs/prog_last.log
  done
  [[ $ok == 1 ]] && uv run python scripts/e226_live_vjepa.py score 2>&1 | grep -v -i "redirect\|loading weights"
else
  echo "FAILED E226 smoke"; tail -5 data/runs/e226_smoke.log
fi
echo "== done $(date)"
