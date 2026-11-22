"""E97: the live observer on the sharpest recent frame (variance of the Laplacian) vs the raw newest frame (k2/EXPERIMENTS.md E97).
CPU, no reads. As E94's compare: one question per call, `when` from the "never unknown" read; paired video bootstrap
(10,000 resamples, seed 0). Writes results/understanding/e97_compare.md.
Usage: uv run python scripts/e97_compare.py
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e73_paired import score  # noqa: E402
from e93_compare import merged  # noqa: E402
from e94_frames import _now  # noqa: E402
from k2_bench.understanding import questions, summarise  # noqa: E402

RUNS = Path("data/runs")
KEYS = ("understanding", "now", "when_10s", "order", "presence", "error")


def main():
    vids = json.loads((RUNS / "e93_live" / "meta.json").read_text())["videos"]
    qs = [q for q in questions("dev") if q["video"] in vids]
    runs = ("e97_sharp", "e94_raw", "e94_gate", "e70_trig_step")
    res = {r: {v: merged(r, v) for v in vids} for r in runs}
    full = {r: summarise(qs, res[r]) for r in runs}
    L = ["# E97 — live observer on the sharpest frame of the last 4 s vs the newest frame (replayed at live's note times)", "",
         f"{len(vids)} videos ({len(qs)} questions); 9B reader, one question per call. `now` is judged by the 9B (model-judged).", "",
         "| Memory | " + " | ".join(KEYS) + " |", "|---|" + "---|" * len(KEYS)]
    L += [f"| {r} | " + " | ".join(f"{(full[r][k] or 0):.1%}" for k in KEYS) + " |" for r in runs]
    picks = np.random.default_rng(0).choice(vids, (10000, len(vids)), replace=True)
    L += ["", "| A − B | measure | difference | 95 % interval (videos resampled) | excludes 0 |", "|---|---|---|---|---|"]
    out = {}
    for a, b in (("e97_sharp", "e94_raw"), ("e97_sharp", "e94_gate")):
        for key in ("understanding", "now"):
            f = (lambda r, p: score(qs, res[r], p)) if key == "understanding" else (lambda r, p: _now(qs, res[r], p, summarise))
            d = np.array([f(a, p) - f(b, p) for p in picks])
            lo, hi = np.percentile(d, [2.5, 97.5])
            diff = (full[a][key] or 0) - (full[b][key] or 0)
            out[a, b, key] = (diff, lo, hi)
            L.append(f"| {a} − {b} | {key} | {diff * 100:+.1f} | {lo * 100:+.1f} … {hi * 100:+.1f} | {'yes' if lo > 0 or hi < 0 else 'no'} |")
    d, lo, hi = out["e97_sharp", "e94_raw", "now"]
    du, lou, hiu = out["e97_sharp", "e94_raw", "understanding"]
    L += ["", f"Rule (EXPERIMENTS.md E97, fixed before): (i) sharpness helps *now* if sharp − raw on `now` ≥ +4 points with the "
          f"interval excluding 0: {'met' if d >= 0.04 and lo > 0 else 'not met'} ({d * 100:+.1f}, {lo * 100:+.1f} … {hi * 100:+.1f}); "
          f"(ii) adopt in the prototype if sharp − raw on understanding > 0 with the interval excluding 0: "
          f"{'met' if du > 0 and lou > 0 else 'not met'} ({du * 100:+.1f}, {lou * 100:+.1f} … {hiu * 100:+.1f}). Sharp − gate reported."]
    Path("results/understanding/e97_compare.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
