"""E223: Meta's V-JEPA 2 with its Something-Something head as K2's take / put specialist (k2/EXPERIMENTS.md E223).

E221: the 4B, asked directly, places takes and puts poorly (AUROC 0.65 / 0.63). E222: a larger VLM of the same family
does not help. Something-Something v2 labels short clips of hands by motion ("Picking [something] up", "Putting
[something] on a surface"), and Meta publishes a classifier trained on it (V-JEPA 2 ViT-L, 376 M parameters, MIT).
At each of E204's looks it reads 16 frames at 4 fps centred on the look (2 s before to 1.75 s after), the whole view
at 256 x 256. Take = labels starting "Picking" or "Taking"; put = labels starting "Putting". K2's rule, fixed, no
threshold: if the 4B's verb is neither taking nor putting and the classifier's top label is a take (put), the verb
becomes taking (putting) with the same object. Nothing is trained or tuned here.
`look [SECONDS]` (GPU, every video) -> data/e185/e223_vjepa/V.jsonl; `score` -> results/understanding/e223_vjepa_motion.md.
"""
import json
import sys
import time

import cv2
import numpy as np

sys.path[:0] = ["src", "scripts"]
from e185_hd_epic import CLASSES, DEV, OUT, SMALL, boot, f1, match, signflip, verb_class, videos  # noqa: E402

MODEL, REV = "facebook/vjepa2-vitl-fpc16-256-ssv2", "4aa02df83918538fc21cfaf576382fa20e489a80"
RUN, FPS, N, SIDE = "e223_vjepa", 4.0, 16, 256
TAKE, PUT = ("Picking", "Taking"), ("Putting",)


def look(seconds=None):
    import torch
    from k2_bench.video import sample_frames
    from transformers import AutoModelForVideoClassification
    m = AutoModelForVideoClassification.from_pretrained(MODEL, revision=REV, dtype=torch.float16).to("mps").eval()
    names = [m.config.id2label[i] for i in range(len(m.config.id2label))]
    take, put = ([i for i, n in enumerate(names) if n.startswith(g)] for g in (TAKE, PUT))
    mean, std = (torch.tensor(x, device="mps", dtype=torch.float16).view(1, 1, 3, 1, 1)
                 for x in ((0.485, 0.456, 0.406), (0.229, 0.224, 0.225)))
    out = OUT / (RUN if seconds is None else RUN + "_smoke")
    out.mkdir(parents=True, exist_ok=True)
    for v in videos()[:1] if seconds else videos():
        dest = out / f"{v}.jsonl"
        if dest.exists() and dest.stat().st_size:
            continue
        due = [json.loads(x)["t"] for x in open(OUT / "e204_defs" / f"{v}.jsonl")]
        due = [t for t in due if seconds is None or t <= seconds]
        rows, buf, end = [], [], None

        def clip(t):
            """N frames at 4 fps from t - 2 s; the first / last frame repeats at the video's ends."""
            ts = np.array([x for x, _ in buf])
            x = np.stack([buf[int(np.abs(ts - (t - N / FPS / 2 + i / FPS)).argmin())][1] for i in range(N)])
            t0 = time.perf_counter()
            x = torch.from_numpy(x).to("mps").permute(0, 3, 1, 2)[None].to(torch.float16) / 255
            with torch.no_grad():
                p = m(pixel_values_videos=(x - mean) / std).logits.float().softmax(-1)[0].cpu().numpy()
            rows.append({"t": t, "ms": (time.perf_counter() - t0) * 1000, "top": names[int(p.argmax())],
                         "p_top": round(float(p.max()), 4), "take": round(float(p[take].sum()), 4),
                         "put": round(float(p[put].sum()), 4)})

        for end, f in sample_frames(SMALL / f"{v}.mp4", FPS):
            buf.append((end, cv2.resize(f, (SIDE, SIDE), interpolation=cv2.INTER_AREA)))
            del buf[:-(2 * N)]
            while due and end >= due[0] + (N / 2 - 1) / FPS - 1e-6:
                clip(due.pop(0))
            if not due:
                break
        while due:
            clip(due.pop(0))
        dest.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
        print(v, len(rows), "looks, median", round(np.median([r["ms"] for r in rows])), "ms", flush=True)


def override(r, m):
    """K2's fixed rule: the classifier's top label corrects a verb that is neither taking nor putting."""
    a = r["text"].get("action", "")
    w = a.strip().lower().split(" ")[0].strip(" .:,") if a else ""
    new = "taking" if m["top"].startswith(TAKE) else "putting" if m["top"].startswith(PUT) else None
    if w in ("taking", "putting") or new is None:
        return r
    return {**r, "text": {**r["text"], "action": f"{new} {' '.join(a.split(' ')[1:])}".strip()}}


def score():
    from e196_min_event import entries
    from e202_chance import excess
    from k2_bench.datasets import hd_epic
    from pathlib import Path
    from sklearn.metrics import roc_auc_score
    V = videos()
    nar = [x for x in hd_epic.narrations() if x["participant_id"] in DEV]
    acts = {v: [{"t": x["start_timestamp"], "e": x["end_timestamp"], "c": x["main_action_classes"][0][0]} for x in nar
                if x["video_id"] == v and x["main_action_classes"] and x["main_action_classes"][0][0] in CLASSES] for v in V}
    B, M = ({v: [json.loads(x) for x in open(OUT / d / f"{v}.jsonl")] for v in V} for d in ("e204_defs", RUN))
    assert all([r["t"] for r in B[v]] == [r["t"] for r in M[v]] for v in V)
    base, new = "E204 (two frames + definitions)", "+ V-JEPA 2's take / put"
    arms = {base: B, new: {v: [override(r, m) for r, m in zip(B[v], M[v], strict=True)] for v in V}}
    rng = np.random.default_rng(0)
    L = ["# E223: Meta's V-JEPA 2 (Something-Something head) as K2's take / put specialist (39 dev videos; objective)", "",
         "| Arm | entries | F1 3 s | above chance 1 s | above chance 3 s | take named during take | put named during put |",
         "|---|---|---|---|---|---|---|"]
    ex = {}
    under = lambda v, t: [a for a in acts[v] if a["t"] <= t <= max(a["e"], a["t"] + 0.5)]  # noqa: E731
    for name, R in arms.items():
        E = {v: entries(R[v], {r["t"] for r in R[v]}, 0.0) for v in V}
        for tau in (1, 3):
            rs = {v: excess(E[v], acts[v], B[v][-1]["t"], tau, rng) for v in V}
            ex[(name, tau)] = {v: rs[v][0] - rs[v][1] for v in V}
        k = {0: [0, 0], 1: [0, 0]}
        for v in V:
            for r in R[v]:
                u = under(v, r["t"])
                if u and u[-1]["c"] in k:
                    k[u[-1]["c"]][0] += u[-1]["c"] in verb_class(r["text"].get("action", ""))
                    k[u[-1]["c"]][1] += 1
        L.append(f"| {name} | {sum(len(E[v]) for v in V)} | {f1(*np.sum([match(E[v], acts[v], 3)[:4] for v in V], 0)):.3f} | "
                 f"{np.mean(list(ex[(name, 1)].values())):.3f} | {np.mean(list(ex[(name, 3)].values())):.3f} | "
                 f"{k[0][0] / max(1, k[0][1]):.1%} | {k[1][0] / max(1, k[1][1]):.1%} |")
    L += ["", "How well the classifier separates looks during the action from all other looks (diagnostic; the 4B's own "
          "yes / no had 0.650 and 0.630, E221):"]
    for name, c in (("take", 0), ("put", 1)):
        y = np.array([any(a["c"] == c for a in under(v, r["t"])) for v in V for r in M[v]])
        s = np.array([r[name] for v in V for r in M[v]])
        top = np.array([r["top"].startswith(TAKE if c == 0 else PUT) for v in V for r in M[v]])
        L.append(f"- {name}: AUROC {roc_auc_score(y, s):.3f}; top label on {top.mean():.1%} of looks ({top[y].mean():.1%} "
                 "during the action)")
    L += ["", "Per-video differences of F1 above chance (with V-JEPA 2 − E204):"]
    lo = None
    for tau in (1, 3):
        d = [ex[(new, tau)][v] - ex[(base, tau)][v] for v in V]
        lo, h = boot(d)
        L.append(f"- τ {tau} s: {np.mean(d):+.3f} ({lo:+.3f} … {h:+.3f}), sign-flip p {signflip(d):.3f}")
    sec = sum(r["ms"] for v in V for r in M[v]) / 1000
    L += ["", f"Classifier: {np.median([r['ms'] for v in V for r in M[v]]) / 1000:.2f} s a clip, "
          f"{sec / sum(B[v][-1]['t'] + 2 for v in V):.0%} of the GPU at a look every 2 s, on top of the 4B's.", "",
          f"Rule (EXPERIMENTS.md E223, fixed before): proposed if the difference at 3 s has an interval above 0: "
          f"{'met' if lo > 0 else 'not met'}."]
    Path("results/understanding/e223_vjepa_motion.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    if sys.argv[1] == "look":
        look(float(sys.argv[2]) if len(sys.argv) > 2 else None)
    else:
        score()
