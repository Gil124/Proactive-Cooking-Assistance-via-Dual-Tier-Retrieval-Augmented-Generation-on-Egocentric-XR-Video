"""Cached live fine log for the FU scripts: e100_fine_steps.fine_logs() refits 42 classifiers on every call (minutes of
multi-core CPU), too heavy beside a live GPU run. install() computes it once into data/runs/fu_fine_logs.json and points
fu13_alert_look / fu16_review at the cached copy. Same values (floats round-trip through JSON exactly).
"""
import json
import sys
from pathlib import Path

sys.path[:0] = ["src", "scripts", "scripts/fusion"]
CACHE = Path("data/runs/fu_fine_logs.json")


def cached():
    if not CACHE.exists():
        from e100_fine_steps import fine_logs
        logs, acc = fine_logs()
        CACHE.write_text(json.dumps({"logs": {v: [{k: (str(x) if k == "text" else x) for k, x in s.items()} for s in L]
                                              for v, L in logs.items()}, "acc": acc}, default=lambda o: o.item()))
    d = json.loads(CACHE.read_text())
    return d["logs"], d["acc"]


def install():
    import fu13_alert_look
    import fu16_review
    memo = cached()
    fu13_alert_look.fine_logs = fu16_review.fine_logs = lambda: memo
