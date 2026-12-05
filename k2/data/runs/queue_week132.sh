#!/bin/zsh
# E216 (EXPERIMENTS.md): swapping the observer. Waits for E215 (one GPU job at a time), then checks the instruction
# reuse per model, runs both looks on all 39 dev videos (Qwen3-VL 2B first, then Gemma 4 E2B), then scores.
cd "$(dirname $0)/../.."
until grep -qE "^== done|FAILED" data/runs/queue_week131.log; do sleep 300; done
echo "== E216 $(date)"
V=$(uv run python -c "import sys;sys.path.insert(0,'scripts');from e185_hd_epic import videos;print(' '.join(videos()))" 2>/dev/null)
for m in qwen3vl_2b_mlx4 gemma4_e2b_mlx4; do
  uv run python scripts/e216_swap.py check $m > data/runs/e216_last.log 2>&1 || { echo "FAILED check $m"; tail -5 data/runs/e216_last.log; continue; }
  grep -E "reuse|failed" data/runs/e216_last.log
done
for m in qwen3vl_2b_mlx4 gemma4_e2b_mlx4; do
  [[ -f data/e185/e216_reuse_$m.json ]] || continue
  for a in new one; do
    echo "-- $m $a $(date)"
    for v in ${=V}; do
      uv run python scripts/e216_swap.py look $m $a $v > data/runs/e216_last.log 2>&1 || { echo "FAILED $m $a $v"; tail -5 data/runs/e216_last.log; break; }
      grep looks data/runs/e216_last.log
    done
  done
done
uv run python scripts/e216_swap.py score 2>&1 | grep -v -i "redirect\|loading weights"
echo "== done $(date)"
