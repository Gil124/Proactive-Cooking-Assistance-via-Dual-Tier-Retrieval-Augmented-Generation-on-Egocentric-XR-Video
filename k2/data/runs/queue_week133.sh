#!/bin/zsh
# E218 (CPU, once E215 has ended; overlaps E216's reuse check, disclosed) and E217 (GPU, after E216). EXPERIMENTS.md.
cd "$(dirname $0)/../.."
until grep -qE "^== E216|FAILED" data/runs/queue_week132.log; do sleep 300; done
echo "== E218 $(date)"
uv run python scripts/e218_learned_gate.py 2>&1 | grep -v -i "redirect\|loading weights" || echo "FAILED E218"
until grep -qE "^== done" data/runs/queue_week132.log; do sleep 600; done
echo "== E217 $(date)"
V=$(uv run python -c "import sys;sys.path.insert(0,'scripts');from e185_hd_epic import videos;print(' '.join(videos()))" 2>/dev/null)
for a in back ago1; do
  for v in ${=V}; do
    uv run python scripts/e217_look_back.py look $a $v > data/runs/e217_last.log 2>&1 || { echo "FAILED $a $v"; tail -5 data/runs/e217_last.log; exit 1; }
    grep looks data/runs/e217_last.log
  done
done
uv run python scripts/e217_look_back.py score 2>&1 | grep -v -i "redirect\|loading weights"
echo "== done $(date)"
