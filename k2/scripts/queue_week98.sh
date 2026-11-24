#!/bin/zsh
# E161 (k2/EXPERIMENTS.md): SigLIP 2 retrieved looks under wordings 2 and 3 (when, order), then the unions. One GPU job.
cd "$(dirname "$0")/.."
for P in 2 3; do
  echo "== siglip2 looks, wording $P $(date)"
  E154_ENC=siglip2 E133_PROMPT=$P uv run python scripts/e154_when_retrieve.py > data/runs/e161_when_sig_p$P.log 2>&1 || { echo FAILED; exit 1; }
  E154_ENC=siglip2 E133_PROMPT=$P uv run python scripts/e158_order_retrieve.py > data/runs/e161_order_sig_p$P.log 2>&1 || { echo FAILED; exit 1; }
  uv run python scripts/e161_union.py $P > data/runs/e161_p$P.log 2>&1 || { echo FAILED; exit 1; }
  tail -1 data/runs/e161_p$P.log
done
echo "== done $(date)"
