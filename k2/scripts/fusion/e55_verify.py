"""E55: a local VLM checks the DAG tracker's least-sure calls (k2/EXPERIMENTS.md E55). No API; Mac (MLX).

Base: SigLIP 2 lovo posteriors (data/e44_post/lovo_siglip2_so400m, E54), FU9's DAG lag 32 s tracker (β = 1), FU2's
calls. Per held-out video, calls with top marginal below the 30th percentile of the training videos' call marginals
are verified: Qwen3.5 4B (MLX 4-bit, thinking off, temperature 0) sees frames t - 2 s and t and picks among the
tracker's top-2 labels and "something else". The answer replaces the call (bg / "something else" -> bg).
Cache: data/e55/{v}.json. Writes results/fusion/e55_verify.md.
Usage: uv run python scripts/fusion/e55_verify.py
"""
import collections
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.argv = [sys.argv[0], "siglip2_so400m", "lovo"]
sys.path.insert(0, "scripts/fusion")
sys.path.insert(0, "src")
import fu9_soft as F9  # noqa: E402
from k2_bench.datasets import captaincook4d  # noqa: E402
from k2_bench.video import sample_frames  # noqa: E402

LABELS, STEPS, DEV = F9.LABELS, F9.STEPS, F9.DEV
VLM = "mlx-community/Qwen3.5-4B-MLX-4bit"
Q, GAP = 0.30, 2.0
OUT = Path("data/e55")
DESC = {"crack": "cracking eggs into a bowl", "mix_eggs": "whisking or mixing the eggs",
        "season": "adding salt or pepper", "heat_fat": "putting oil or butter in the pan and heating it",
        "eggs_into_pan": "pouring the eggs into the pan", "cook": "stirring or cooking the eggs in the pan",
        "plate": "moving the cooked eggs onto a plate"}
LABS = STEPS + ["bg"]


def calls(v):
    """FU2's non-error calls of v with the lag-32 tracker's call, top marginal and top-2 labels."""
    t = np.array([r["t"] for r in F9.data[v][0]])
    P = np.load(f"data/e44_post/lovo_siglip2_so400m/{v}.npz")["P"]
    S, post = F9.track(P, F9.stay_fit([u for u in DEV if u != v]), 1.0, F9.LAG)
    marg = np.stack([post[:, [i for i, (_, c) in enumerate(S) if c == l]].sum(1) for l in LABS], 1)
    out = []
    for r in (x for x in F9.f3.rows if x["v"] == v and x["kind"] != "error"):
        k = max(int(np.searchsorted(t, r["t"], side="right")) - 1, 0)
        o = np.argsort(-marg[k])
        out.append({"t": r["t"], "truth": r["truth"], "est": LABS[o[0]], "top2": [LABS[o[0]], LABS[o[1]]],
                    "conf": float(marg[k, o[0]])})
    return out


def question(top2):
    opts = [DESC[l] for l in top2 if l != "bg"] + ["something else (none of these steps)"]
    keys = "ABC"[:len(opts)]
    q = ("These two frames are from a head-mounted camera, 2 seconds apart, while someone makes scrambled eggs. "
         "Which is the person doing right now?\n" + "\n".join(f"{k}. {o}" for k, o in zip(keys, opts)) +
         "\nAnswer with the letter only.")
    return q, [l for l in top2 if l != "bg"] + ["bg"], keys


def frames(v, ts):
    """RGB frames nearest each time (4 fps decode in order, as data/emb1)."""
    need = sorted(set(ts))
    got, j = {}, 0
    for t, f in sample_frames(captaincook4d.video_path(v), 4.0):
        while j < len(need) and need[j] <= t + 0.125:
            got[need[j]] = f
            j += 1
        if j >= len(need):
            break
    return got


def main():
    from mlx_vlm import generate, load
    from mlx_vlm.prompt_utils import apply_chat_template
    from PIL import Image

    F9.f3.P_START = F9.P_START_S
    C = {v: calls(v) for v in DEV}
    model, proc = None, None
    OUT.mkdir(parents=True, exist_ok=True)
    for v in DEV:
        cache = OUT / f"{v}.json"
        if cache.exists():
            C[v] = json.load(open(cache))
            continue
        thr = np.quantile([c["conf"] for u in DEV if u != v for c in C[u]], Q)
        todo = [c for c in C[v] if c["conf"] < thr]
        F = frames(v, [max(0.0, c["t"] - GAP) for c in todo] + [c["t"] for c in todo])
        if model is None:
            model, proc = load(VLM)
        for c in C[v]:
            c["verified"] = bool(c["conf"] < thr)
            c["final"] = c["est"]
            if not c["verified"]:
                continue
            q, labs, keys = question(c["top2"])
            p = apply_chat_template(proc, model.config, q, num_images=2, enable_thinking=False)
            imgs = [Image.fromarray(F[max(0.0, c["t"] - GAP)]), Image.fromarray(F[c["t"]])]
            a = getattr(generate(model, proc, p, image=imgs, max_tokens=8, temperature=0.0, verbose=False), "text", "")
            m = re.search(f"[{keys}]", a.split("</think>")[-1].upper())
            c["answer"] = a.strip()
            c["final"] = labs[keys.index(m.group(0))] if m else c["est"]
        json.dump(C[v], open(cache, "w"))
        print(v, f"{sum(c['verified'] for c in C[v])} of {len(C[v])} calls verified", flush=True)
    score(C)


def score(C):
    L = ["# E55 — local VLM (Qwen3.5 4B) verifies the DAG tracker's least-sure calls", "",
         "SigLIP 2 lovo head, DAG lag 32 s (β = 1); calls below the training videos' 30th percentile of top marginal "
         "verified on frames t − 2 s and t (EXPERIMENTS.md E55).", "",
         "| Calls | K1-step calls right | non-K1 calls given a K1 step |", "|---|---|---|"]
    for name, key in (("tracker (FU9 reference)", "est"), ("tracker + VLM verifier", "final")):
        k1 = [c for v in DEV for c in C[v] if c["truth"] in STEPS]
        nb = [c for v in DEV for c in C[v] if c["truth"] not in STEPS]
        ok, fp = sum(c[key] == c["truth"] for c in k1), sum(c[key] != "bg" for c in nb)
        L.append(f"| {name} | {ok / len(k1):.1%} ({ok} / {len(k1)}) | {fp / len(nb):.1%} ({fp} / {len(nb)}) |")
    ver = [c for v in DEV for c in C[v] if c.get("verified")]
    allc = sum(len(C[v]) for v in DEV)
    ch = collections.Counter((c["est"] == c["truth"], c["final"] == c["truth"]) for c in ver)
    L += ["", f"Verified {len(ver)} of {allc} calls ({len(ver) / allc:.0%}). On them: tracker right "
          f"{np.mean([c['est'] == c['truth'] for c in ver]):.0%}, after the VLM {np.mean([c['final'] == c['truth'] for c in ver]):.0%}; "
          f"changed {sum(c['final'] != c['est'] for c in ver)}; fixed {ch[(False, True)]}, broken {ch[(True, False)]}.", "",
          "Rule (fixed before): adopt if K1-step calls right ≥ 63.6 % with non-K1 given a step ≤ 14.4 %."]
    Path("results/fusion/e55_verify.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
