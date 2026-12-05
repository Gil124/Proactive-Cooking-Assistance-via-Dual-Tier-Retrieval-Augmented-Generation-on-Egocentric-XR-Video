#!/bin/zsh
# Observer-bottleneck programme (EXPERIMENTS.md): E217 (look back), E221 (yes / no take / put), E220 (hand zoom), E216 (swap
# the observer). Smoke tests passed in queue_week134. After the other sessions' jobs (queue_week139, then FU30 in queue_week141; restarted before any work).
cd "$(dirname $0)/../.."
until grep -qE "^== done" data/runs/queue_week141.log 2>/dev/null; do sleep 120; done
V=$(uv run python -c "import sys;sys.path.insert(0,'scripts');from e185_hd_epic import videos;print(' '.join(videos()))" 2>/dev/null)
run() {  # run SCRIPT ARGS... over every video
  for v in ${=V}; do
    uv run python "$@" $v > data/runs/prog_last.log 2>&1 || { echo "FAILED $* $v"; tail -5 data/runs/prog_last.log; return 1; }
    grep looks data/runs/prog_last.log
  done
}
echo "== E217 $(date)"
run scripts/e217_look_back.py look back && run scripts/e217_look_back.py look ago1 && \
  uv run python scripts/e217_look_back.py score 2>&1 | grep -v -i "redirect\|loading weights"
echo "== E221 $(date)"
run scripts/e221_probes.py look && uv run python scripts/e221_probes.py score 2>&1 | grep -v -i "redirect\|loading weights"
echo "== E220 $(date)"
run scripts/e220_hand_zoom.py look && uv run python scripts/e220_hand_zoom.py score 2>&1 | grep -v -i "redirect\|loading weights"
echo "== E216 $(date)"
for m in qwen3vl_2b_mlx4 gemma4_e2b_mlx4; do for a in new one; do echo "-- $m $a $(date)"; run scripts/e216_swap.py look $m $a; done; done
uv run python scripts/e216_swap.py score 2>&1 | grep -v -i "redirect\|loading weights"
echo "== done $(date)"
