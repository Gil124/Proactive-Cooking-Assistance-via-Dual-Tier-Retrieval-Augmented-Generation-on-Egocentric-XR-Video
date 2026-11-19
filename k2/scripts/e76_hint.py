"""E76: K2's observer told the step tracker's current step, at E66's sparse schedule (k2/EXPERIMENTS.md E76). GPU (MLX).

At each call time kept by E66 (data/runs/e66_trig), K2 v3's observer (Qwen3.5 4B MLX, food_any) is run on that 4 fps frame.
Arm `plain`: unchanged prompt. This is a fresh control, because the anchored item menu now grows from these calls only.
Arm `hint`: one line before "Look at the image now": the online three-head tracker's step at that second (as E70's step
log: lag 0, E56b γ, lovo heads), or "none of the egg steps". The notes go into K2 v3's memory builder. Writes
data/runs/e76_{arm}/; `scripts/e70_steps.py e76_{arm} e76_{arm}_step` then adds the step log.
Usage: uv run python scripts/e76_hint.py plain|hint
"""
import json
import os
import sys
import time

import numpy as np

ARM = sys.argv[1]
os.environ["K2_OBSERVE"] = "food_any"
sys.argv = [sys.argv[0], "siglip2_so400m", "lovo"]
sys.path.insert(0, "scripts/fusion")
sys.path.insert(0, "src")
import fu9_soft as F9  # noqa: E402
from k2_bench import memory  # noqa: E402
from k2_bench.paths import RUNS  # noqa: E402

M, SRC, OUT = "qwen35_4b_mlx4", RUNS / "e66_trig", RUNS / f"e76_{ARM}"
LABS = F9.STEPS + ["bg"]
OTHER = F9.LABELS.index("other")
PHRASE = {"crack": "cracking eggs", "mix_eggs": "whisking / beating the eggs", "season": "adding salt or pepper",
          "heat_fat": "heating oil or butter in the pan", "eggs_into_pan": "pouring the eggs into the pan",
          "cook": "cooking / stirring the eggs in the pan", "plate": "putting the food on a plate / serving",
          "bg": "none of the egg steps"}  # as e70_steps.py
HINT = ("A step tracker following the recipe thinks the person is now: {step}. It is often wrong; use it only if it "
        "fits what you see.\nLook at the image now")


def tracker(v, g):
    z = np.load(f"data/e44_post/e54_late3/{v}.npz")
    P = z["P"].copy()
    P[:, OTHER] *= g
    S, post = F9.track(P, F9.stay_fit([u for u in F9.DEV if u != v]), 1.0, 0)
    lab = np.stack([post[:, [i for i, (_, c) in enumerate(S) if c == l]].sum(1) for l in LABS], 1).argmax(1)
    return z["t"], [LABS[i] for i in lab]


def main():
    from k2_bench.datasets import captaincook4d
    from k2_bench.models import load_model
    from k2_bench.video import sample_frames

    F9.f3.P_START = F9.P_START_S
    g = json.load(open("results/fusion/e57_e56b_online_gamma.json"))["e54_late3"]
    meta = json.loads((SRC / "meta.json").read_text())
    (OUT / M).mkdir(parents=True, exist_ok=True)
    obs = load_model(M, "mps")
    base = obs.prompt
    assert "Look at the image now" in base
    for v in meta["videos"]:
        if (OUT / M / f"{v}.memory.json").exists():
            continue
        src = [json.loads(x) for x in open(SRC / M / f"{v}.jsonl")]
        want = [r["t"] for r in src if r.get("called")]
        ts, steps = tracker(v, g[v])
        obs.video = v
        obs.reset()
        rows, k = [], 0
        for t, f in sample_frames(captaincook4d.video_path(v), 4.0):
            if k >= len(want):
                break
            if abs(t - want[k]) > 0.13:
                continue
            j = max(int(np.searchsorted(ts, t, side="right")) - 1, 0)
            obs.prompt = base.replace("Look at the image now", HINT.format(step=PHRASE[steps[j]]), 1) if ARM == "hint" else base
            obs.t_now = t
            t0 = time.perf_counter()
            o = obs.observe(f)
            rows.append({"t": t, "forwarded": True, "called": True, "ms": (time.perf_counter() - t0) * 1000,
                         "obs": {"text": o.text}, **({"hint": steps[j]} if ARM == "hint" else {})})
            k += 1
        assert k == len(want), (v, k, len(want))
        rows.append({"t": src[-1]["t"], "forwarded": False, "called": False})
        with open(OUT / M / f"{v}.jsonl", "w") as fh:
            fh.writelines(json.dumps(r) + "\n" for r in rows)
        memory.build(OUT / M, v)
        print(v, k, "calls", flush=True)
    (OUT / "meta.json").write_text(json.dumps({**meta, "run_id": OUT.name, "e76_arm": ARM, "e76_schedule": "e66_trig"},
                                              indent=1))


if __name__ == "__main__":
    main()
