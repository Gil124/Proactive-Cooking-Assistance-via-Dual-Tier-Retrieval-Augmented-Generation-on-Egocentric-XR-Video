"""E183: K2 alone, live, with the Qwen3.5 2B observer instead of the 4B (k2/EXPERIMENTS.md E183). No API.

Two live runs with the 2B (`e179_live_2b`, `e179_live_2b_r2`; data/e62/{v}_k2only_2b{,_r2}.jsonl; the memory folder keeps
E75's name `qwen35_4b_mlx4`) against the 4B's two runs (E179 `e179_live`, E181 `e179_live_r2`): L1 against the author's
onsets (E174's verb classes) per run and mean of the two; note delay per video; seconds per look; and the 9B reader's
understanding on the first 2B run vs E180 (the 4B's first run). Writes results/understanding/e183_live_2b.md.
Usage: uv run python scripts/e183_live_2b.py
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e174_onset_rescore import TAUS, obs_class, step_class  # noqa: E402
from e178_live_free import M, VIDS  # noqa: E402
from k2_bench.paths import RUNS  # noqa: E402
from k2_bench.understanding import questions, summarise  # noqa: E402
from onset_author_check import EXCLUDE, LAB  # noqa: E402

RUNS_ = {"e179_live": ("4B, run 1", "_k2only"), "e179_live_r2": ("4B, run 2", "_k2only_r2"),
         "e179_live_2b": ("2B, run 1", "_k2only_2b"), "e179_live_2b_r2": ("2B, run 2", "_k2only_2b_r2")}


def main():
    clips = {c["id"]: c for c in LAB["clips"]}
    au = {i: v["t"] for i, v in LAB["labels"].items() if v["t"] is not None and not v["absent"] and i not in EXCLUDE}
    qs = {q["qid"]: q for q in questions("dev")}
    cls = {i: step_class(re.search(r'"(.+)"', clips[i]["question"])[1]) for i in au}
    obsv = [i for i in au if cls[i]]
    L = ["# E183 — K2 alone live: the 2B observer vs the 4B", "", f"14 dev videos; {len(obsv)} hand-marked onsets with a verb in the observer's list.", "",
         "| Run | " + " | ".join(f"{t} s" for t in TAUS) + " | notes | note delay median / worst p95 |", "|---|" + "---|" * (len(TAUS) + 2)]
    l5, p95 = {}, {}
    for r, (nm, src) in RUNS_.items():
        mem = {v: json.loads((RUNS / r / M / f"{v}.memory.json").read_text())["tracks"]["action"] for v in VIDS}
        row = [sum(any(abs(e["t_start"] - au[i]) <= t and obs_class(e["text"]) == cls[i] for e in mem[qs[i]["video"]]) for i in obsv) for t in TAUS]
        l5[r] = row[TAUS.index(5)]
        nd = {v: [json.loads(x)["note"]["delay_s"] for x in open(f"data/e62/{v}{src}.jsonl") if '"note"' in x] for v in VIDS}
        p95[r] = max(np.percentile(d, 95) for d in nd.values())
        L.append(f"| {nm} | " + " | ".join(f"{x} / {len(obsv)}" for x in row) + f" | {sum(map(len, nd.values()))} | "
                 f"{np.median([x for d in nd.values() for x in d]):.1f} / {p95[r]:.1f} s |")
    m4 = (l5["e179_live"] + l5["e179_live_r2"]) / 2
    m2 = (l5["e179_live_2b"] + l5["e179_live_2b_r2"]) / 2
    allq = [q for q in questions("dev") if q["video"] in VIDS]
    suf = "understanding.Lqwen359bmlx4bits.json"
    res = {r: {v: json.loads((RUNS / r / M / f"{v}.{suf}").read_text()) for v in VIDS} for r in ("e179_live", "e179_live_2b")}
    s = {r: summarise(allq, res[r]) for r in res}
    picks = np.random.default_rng(0).choice(VIDS, (2000, len(VIDS)), replace=True)

    def u(r, p):
        return summarise([q for q in allq if q["video"] in set(p)], {v: res[r][v] for v in set(p)})["understanding"]
    d = [u("e179_live_2b", p) - u("e179_live", p) for p in picks]
    diff = s["e179_live_2b"]["understanding"] - s["e179_live"]["understanding"]
    L += ["", "| Reader on run 1 | understanding | now | when ±10 s | order | presence | error |", "|---|---|---|---|---|---|---|"]
    for r, nm in (("e179_live", "4B"), ("e179_live_2b", "2B")):
        x = s[r]
        L.append(f"| {nm} | {x['understanding']:.1%} | {x['now']:.1%} | {x['when_10s']:.1%} | {x['order']:.1%} | {x['presence']:.1%} | {x['error']:.1%} |")
    ok = max(p95["e179_live_2b"], p95["e179_live_2b_r2"]) <= 8.0 and m2 >= m4 - 3 and diff >= -0.08
    L += ["", f"2B − 4B understanding: {diff * 100:+.1f} (95 % interval {np.percentile(d, 2.5) * 100:+.1f} … {np.percentile(d, 97.5) * 100:+.1f}).", "",
          f"Rule (EXPERIMENTS.md E183, fixed before): the 2B can replace the 4B live if (i) its note delay p95 is ≤ 8 s on every video in both runs "
          f"({max(p95['e179_live_2b'], p95['e179_live_2b_r2']):.1f} s), (ii) its mean L1 hits at 5 s over two runs are ≥ the 4B's mean − 3 "
          f"({m2:.1f} vs {m4:.1f}) and (iii) its understanding is ≥ the 4B's − 8 points ({diff * 100:+.1f}): {'met' if ok else 'not met'}."]
    Path("results/understanding/e183_live_2b.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
