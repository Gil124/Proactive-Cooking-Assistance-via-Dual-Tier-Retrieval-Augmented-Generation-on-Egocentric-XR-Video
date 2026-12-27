"""E225: does E223's gain hold with other wordings and other observers? CPU only (k2/EXPERIMENTS.md E225).

E223's saved V-JEPA 2 labels and its fixed rule (`e223.override`) on saved looks at the same times: E205's two
rewordings, E216's two swapped observers. Each against its own run without V-JEPA 2.
-> results/understanding/e225_vjepa_carryover.md
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = ["src", "scripts"]
from e185_hd_epic import OUT, boot, signflip, videos  # noqa: E402
from e222_closing_audit import acts_for  # noqa: E402
from e223_vjepa_motion import RUN, override  # noqa: E402

ARMS = {"wording 2": "e205_A", "wording 3": "e205_B",
        "Qwen3-VL 2B": "e216_qwen3vl_2b_mlx4_new", "Gemma 4 E2B": "e216_gemma4_e2b_mlx4_new"}


def main():
    from e196_min_event import entries
    from e202_chance import excess
    load = lambda d, v: [json.loads(x) for x in open(OUT / d / f"{v}.jsonl")]  # noqa: E731
    V = videos()
    acts = acts_for(V)
    M = {v: {round(r["t"], 2): r for r in load(RUN, v)} for v in V}
    L = ["# E225: V-JEPA 2's take / put with other wordings and observers (dev videos, τ 3 s; objective)", "",
         "| Looks | videos | looks matched | alone | + V-JEPA 2 | difference | sign-flip p | met |", "|---|---|---|---|---|---|---|---|"]
    for name, d in ARMS.items():
        vs = [v for v in V if (OUT / d / f"{v}.jsonl").exists()]
        rng, a, b, hit, n = np.random.default_rng(0), [], [], 0, 0
        for v in vs:
            R = load(d, v)
            m = [M[v].get(round(r["t"], 2)) for r in R]
            hit, n = hit + sum(x is not None for x in m), n + len(R)
            for out, X in ((a, R), (b, [override(r, x) if x else r for r, x in zip(R, m, strict=True)])):
                e = excess(entries(X, {r["t"] for r in X}, 0.0), acts[v], R[-1]["t"], 3, rng)
                out.append(e[0] - e[1])
        diff = [y - x for x, y in zip(a, b, strict=True)]
        lo, hi = boot(diff)
        L.append(f"| {name} | {len(vs)} | {hit / n:.0%} | {np.mean(a):.3f} | {np.mean(b):.3f} | {np.mean(diff):+.3f} "
                 f"({lo:+.3f} … {hi:+.3f}) | {signflip(diff):.3f} | {'yes' if lo > 0 else 'no'} |")
    Path("results/understanding/e225_vjepa_carryover.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
