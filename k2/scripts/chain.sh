#!/bin/zsh
# Keep the GPU busy (PROBLEM_STATE.md): wait for a running queue to finish, then start the next pre-registered one.
# Usage: nohup scripts/chain.sh queue_weekNN queue_weekMM > data/runs/chain_MM.log 2>&1 &
# The next queue starts only if the running one ended with "== done" (a failed queue stops the chain).
cd "$(dirname "$0")/.."
RUNNING=$1 NEXT=$2
while pgrep -f "scripts/${RUNNING}.sh" > /dev/null; do sleep 60; done
if grep -q "^== done" data/runs/${RUNNING}.log; then
  echo "== ${RUNNING} done; starting ${NEXT} $(date)"
  exec ./scripts/${NEXT}.sh > data/runs/${NEXT}.log 2>&1
else
  echo "== ${RUNNING} did not finish cleanly; ${NEXT} not started $(date)"
fi
