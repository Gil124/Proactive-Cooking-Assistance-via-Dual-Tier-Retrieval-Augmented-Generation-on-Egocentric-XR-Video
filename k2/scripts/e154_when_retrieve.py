"""E154: E133 with retrieved windows: the step text's 5 best-matching 3 s windows by Qwen3-VL-Embedding, then the 4B
looks at those only (k2/EXPERIMENTS.md E154). No API. A copy of e133_when_scan.py; only the windows change.
Retrieval: per second, cosine of the cached frame feature (data/emb1/qwen3vl_emb2b, E44c) with the step text's
embedding (data/e104_text.npz, E104); averaged over each 3 s window [t, t + 3); the top 5 windows, greedily, each start
≥ 15 s from those already taken (E133's stride). Answer rule, question and frames as E133.
E133:

K2 v4 answers these from the 9B reader's never-unknown read on `e100c_fine`. Here the 4B (observer's model, thinking off)
looks at 3 s windows every 15 s from 0 s to the asked question's video end (3 frames at 1 fps, 448 px; E125's question:
"Do these frames show the person doing this step: "<step>"? Answer yes or no."). The answer is the start of the yes
window nearest the reader's time (the reader's time if no window is yes, or if the reader gave none, the earliest yes).
Only these questions change; the rest as K2 v4 (with E125's onsets). Within 10 s; paired video bootstrap (10,000,
seed 0) against the reader's answers. `--stub`: no yes anywhere (must reproduce the reader). `--dry`: counts only.
Writes data/runs/e133_when_scan.json and results/understanding/e133_when_scan.md.
E134 / E135: E133_PROMPT=2 / 3: E126's / E127's wording (outputs …_p2 / …_p3).
E160a: E154_ENC=siglip2: SigLIP 2 frame and text features for the retrieval (outputs …_sig).
Usage: [E154_ENC=siglip2] [E133_PROMPT=2|3] uv run python scripts/e133_when_scan.py [--dry | --stub]
"""
import json
import os
import re
import sys
from pathlib import Path

import cv2
import numpy as np

os.environ["E107_K"] = "3"
sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e106_v4 import DEV, fine_logs, merged  # noqa: E402
from e107_error_look import frames  # noqa: E402
from k2_bench.datasets import captaincook4d  # noqa: E402
from k2_bench.understanding import parse_mmss, questions  # noqa: E402

RUNS = Path("data/runs")
STRIDE = 15
PW = os.environ.get("E133_PROMPT", "1")  # E134: "2" (E126's wording), E135: "3" (E127's); own files …_p2 / …_p3
SIG = os.environ.get("E154_ENC") == "siglip2"  # E160: SigLIP 2 (frames and text) for the retrieval, not Qwen3-VL-Embedding
SUF = ("" if PW == "1" else f"_p{PW}") + ("_sig" if SIG else "")
EXP = "E160a" if SIG else {"1": "E154", "2": "E154b"}.get(PW, "E154c")
OUT = RUNS / f"e154_when_retrieve{SUF}.json"
TOP = 5
ASK = {"1": ("These 3 frames, in time order, are from an egocentric cooking video. "
             "Do these frames show the person doing this step: \"{step}\"? Answer yes or no."),
       "2": ("Three frames from a first-person cooking video follow, oldest first. Is the person already working on "
             "\"{step}\" in them? Reply with yes or no only."),
       "3": ("A cooking video, filmed from the cook's eyes: 3 of its frames are attached, in order. Has the step "
             "\"{step}\" begun in these frames? Answer only yes or no.")}[PW]


def retrieved(miss, step, sig=None):
    sig = SIG if sig is None else sig  # E161: both retrievers
    z = np.load("data/e160_siglip_text.npz" if sig else "data/e104_text.npz")
    tx = {str(t): e for t, e in zip(z["texts"], z["e"])}
    out = {}
    for q in miss:
        f = np.load(f"data/emb1/{'siglip2_so400m' if sig else 'qwen3vl_emb2b'}/{q['video']}.npz")
        t, e = f["t"], f["e"].astype(np.float32)
        e /= np.linalg.norm(e, axis=1, keepdims=True) + 1e-8
        c = e @ tx[step[q["qid"]]]
        sc = {int(round(t[i])): float(c[i:i + 3].mean()) for i in range(max(1, len(t) - 2))}
        got = []
        for s0 in sorted(sc, key=lambda k: -sc[k]):
            if all(abs(s0 - g) >= STRIDE for g in got):
                got.append(s0)
            if len(got) == TOP:
                break
        out[q["qid"]] = [(g, g + 3) for g in got]
    return out


def length(v):
    c = cv2.VideoCapture(str(captaincook4d.video_path(v)))
    n, fps = c.get(cv2.CAP_PROP_FRAME_COUNT), c.get(cv2.CAP_PROP_FPS)
    c.release()
    return int(n / fps) if fps else 0


def main(dry, stub):
    logs, _ = fine_logs()
    qs = [q for q in questions("dev") if q["type"] == "when" and q["video"] in DEV]
    step = {q["qid"]: re.search(r'"(.+)"', q["question"])[1] for q in qs}
    miss = [q for q in qs if not any(s["text"] == step[q["qid"]] for s in logs[q["video"]])]
    L_ = {v: length(v) for v in {q["video"] for q in miss}}
    wins = retrieved(miss, step)
    print(len(qs), "when;", len(miss), "without the step in the log;", sum(len(wins[q["qid"]]) for q in miss), "looks", flush=True)
    if dry:
        return
    ans = {q["qid"]: {"said": ["no"] * len(wins[q["qid"]])} for q in miss} if stub else \
        (json.loads(OUT.read_text()) if OUT.exists() else {})
    if not stub:
        from k2_bench.models import load_model
        m = load_model("qwen35_4b_mlx4", "mps")
        for v in sorted(L_):
            vq = [q for q in miss if q["video"] == v and q["qid"] not in ans]
            if not vq:
                continue
            fr = frames(v, {w for q in vq for w in wins[q["qid"]]})
            for q in vq:
                said = []
                for w in wins[q["qid"]]:
                    p = m._template(m.processor, m.config, ASK.format(step=step[q["qid"]]), num_images=3, enable_thinking=False)
                    out = m._generate(m.model, m.processor, p, image=fr[w], max_tokens=8, temperature=0.0, verbose=False)
                    said.append(str(getattr(out, "text", out)).split("</think>")[-1].strip())
                ans[q["qid"]] = {"said": said}
            OUT.write_text(json.dumps(ans, indent=1))
            print(v, len(vq), "questions scanned", flush=True)
    rd = {v: merged("e100c_fine", v) for v in DEV}
    ok_r, ok_s, yes_rate = {}, {}, []
    for q in miss:
        a = rd[q["video"]]["answers"].get(q["qid"]) or {}
        tr = parse_mmss(a.get("time")) or parse_mmss(a.get("answer"))
        yes = [w[0] for w, s in zip(wins[q["qid"]], ans[q["qid"]]["said"]) if s.lower().startswith("yes")]
        yes_rate.append(len(yes) / max(1, len(wins[q["qid"]])))
        ts = tr if not yes else (min(yes, key=lambda t: abs(t - tr)) if tr is not None else yes[0])
        ok_r[q["qid"]] = float(tr is not None and abs(tr - q["t"]) <= 10)
        ok_s[q["qid"]] = float(ts is not None and abs(ts - q["t"]) <= 10)
    vids = sorted({q["video"] for q in miss})
    per = {v: [(ok_s[q["qid"]] - ok_r[q["qid"]]) for q in miss if q["video"] == v] for v in vids}
    picks = np.random.default_rng(0).choice(vids, (10000, len(vids)), replace=True)
    n_all = len(qs)
    d = np.array([sum(x for v in p for x in per[v]) / n_all * len(vids) / len(vids) for p in picks])  # in points of all 111
    lo, hi = np.percentile(d, [2.5, 97.5])
    S, R = sum(ok_s.values()), sum(ok_r.values())
    L = ["# E154 — *when* where the live log lacks the step: the 4B looks at the 5 windows retrieved for the step text" + (" (STUB: no yes)" if stub else "")
         + ("" if PW == "1" else f" — {EXP}: wording {PW}"), "",
         f"{n_all} *when* questions, {len(DEV)} dev videos; {len(miss)} without the step in the log (retrieved: the top {TOP} 3 s windows, starts ≥ {STRIDE} s apart; "
         f"the 4B said yes to {np.mean(yes_rate):.0%} of windows). Objective.", "",
         "| Answer (these questions) | within 10 s |", "|---|---|",
         f"| retrieved looks, yes nearest the reader ({EXP}) | {int(S)} / {len(miss)} |", f"| reader (K2 v4's fallback) | {int(R)} / {len(miss)} |", "",
         f"Scan − reader in points of all {n_all} *when* questions: {(S - R) / n_all * 100:+.1f} ({lo * 100:+.1f} … {hi * 100:+.1f}; "
         "95 % interval, the scanned questions' videos resampled).", "",
         f"Rule (EXPERIMENTS.md {EXP}, fixed before; E133's): the retrieved looks improve *when* if they − reader is ≥ +2 points of all {n_all} with the interval "
         f"excluding 0: {'met' if (S - R) / n_all >= 0.02 and lo > 0 else 'not met'}."]
    Path(f"results/understanding/e154_when_retrieve{SUF}{'_stub' if stub else ''}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main("--dry" in sys.argv, "--stub" in sys.argv)
