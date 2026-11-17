#!/bin/sh
# E13, E14, E14c on the Mac (one GPU job at a time), each scored when done. EXPERIMENTS.md E13–E17.
set -u
go() {  # run_id, then k2 run options
  R=$1; shift
  uv run k2 run --model qwen35_4b_mlx4 --fps 4 --run "$R" "$@" > "data/runs/$R.log" 2>&1
  echo "exit $?" >> "data/runs/$R.log"
  uv run k2 eval --run "$R" > "data/runs/$R.eval.log" 2>&1
  uv run k2 understand --run "$R" > "data/runs/$R.understand.log" 2>&1
  echo "exit $?" >> "data/runs/$R.understand.log"
}
go dev13 --vlm-rate 0.25 --schedule events
go dev14 --vlm-rate 0.25 --schedule events --observe change
go dev14c --schedule events --observe change
