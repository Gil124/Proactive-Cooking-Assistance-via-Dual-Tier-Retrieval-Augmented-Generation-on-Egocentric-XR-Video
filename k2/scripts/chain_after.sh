#!/bin/zsh
# As chain.sh, but waits on a process id (e.g. an earlier chain.sh, which becomes its queue by exec) before checking
# that the queue it ran finished cleanly. Usage: nohup scripts/chain_after.sh PID queue_weekNN queue_weekMM > log 2>&1 &
cd "$(dirname "$0")/.."
PID=$1 RUNNING=$2 NEXT=$3
while kill -0 $PID 2> /dev/null; do sleep 60; done
if grep -q "^== done" data/runs/${RUNNING}.log 2> /dev/null; then
  echo "== ${RUNNING} done; starting ${NEXT} $(date)"
  exec ./scripts/${NEXT}.sh > data/runs/${NEXT}.log 2>&1
else
  echo "== ${RUNNING} did not finish cleanly; ${NEXT} not started $(date)"
fi
