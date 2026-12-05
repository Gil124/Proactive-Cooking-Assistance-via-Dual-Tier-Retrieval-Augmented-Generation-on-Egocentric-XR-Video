#!/bin/zsh
# AG03 (Agent session, Notes/26; requested 2026-12-05): EUPE ViT-B/16 at 1 fps on the 39 HD-EPIC dev videos. After queue_week134.
cd "$(dirname $0)/../.."
until grep -qE "^== done" data/runs/queue_week134.log; do sleep 120; done
echo "== AG03 smoke $(date)"
uv run --extra light python scripts/agent/ag03_light_pauses.py embed --smoke 2>&1 | grep -v -i "redirect\|loading weights" | sed 's/^== done/AG03 smoke finished/' || { echo "FAILED AG03 smoke"; exit 1; }
echo "== AG03 full $(date)"
uv run --extra light python scripts/agent/ag03_light_pauses.py embed 2>&1 | grep -v -i "redirect\|loading weights" | sed 's/^== done/AG03 embed finished/'
echo "== done $(date)"
