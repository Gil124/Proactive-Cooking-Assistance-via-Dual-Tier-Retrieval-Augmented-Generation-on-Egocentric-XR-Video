"""E175: *when* by a recipe-free rule on the ACTION log (k2/EXPERIMENTS.md E175). No model; CPU.

The step text's verb class and nouns matched to `dev38_clean`'s ACTION entries; the best-matching entry's start (ties:
earliest), else the K2 v3 reader. Scored against the author's onsets as E174.
Writes results/understanding/e175_when_match.md.
Usage: uv run python scripts/e175_when_match.py
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e174_onset_rescore import TAUS, obs_class, signflip, step_class  # noqa: E402
from k2_bench.understanding import parse_mmss, questions  # noqa: E402
from onset_author_check import EXCLUDE, LAB  # noqa: E402

RUNS = Path("data/runs")
STOP = {"the", "and", "into", "with", "for", "until", "from", "then", "this", "that", "over", "minutes", "minute",
        "seconds", "medium", "small", "large", "pieces", "piece", "slowly", "gently", "keep", "about"}


def nouns(text):
    return {w for w in re.findall(r"[a-z]+", text.lower()) if len(w) >= 3 and w not in STOP}


def main():
    clips = {c["id"]: c for c in LAB["clips"]}
    au = {i: v["t"] for i, v in LAB["labels"].items() if v["t"] is not None and not v["absent"] and i not in EXCLUDE}
    qs = {q["qid"]: q for q in questions("dev")}
    mem = {}
    used = 0
    T = {"rule": {}, "reader": {}}
    for i in au:
        v = qs[i]["video"]
        if v not in mem:
            mem[v] = json.loads((RUNS / "dev38_clean" / "qwen35_4b_mlx4" / f"{v}.memory.json").read_text())["tracks"]["action"]
        a = json.loads((RUNS / "dev38_clean" / "qwen35_4b_mlx4" / f"{v}.understanding.Lqwen359bmlx4bitsw.json").read_text())["answers"].get(i) or {}
        rd = parse_mmss(a.get("time")) or parse_mmss(a.get("answer"))
        step = re.search(r'"(.+)"', clips[i]["question"])[1]
        c, n = step_class(step), nouns(step) - {step.split()[0].lower()}
        cand = [(len(n & nouns(e["text"])), -e["t_start"], e["t_start"]) for e in mem[v] if c and obs_class(e["text"]) == c]
        T["reader"][i] = rd
        if cand:
            T["rule"][i] = max(cand)[2]
            used += 1
        else:
            T["rule"][i] = rd
    hit = lambda a, i, t: T[a][i] is not None and abs(T[a][i] - au[i]) <= t
    L = ["# E175 — *when* by a recipe-free matching rule on the ACTION log", "",
         f"{len(au)} usable author onsets; the rule answered from the log for {used}, the reader for the rest. Objective, one annotator.", ""]
    for part, name in (("B", "Part B (26, primary)"), (None, "All 42")):
        ids = [i for i in au if part is None or clips[i]["part"] == part]
        L += [f"## {name}: hits within τ s", "", "| Answer | " + " | ".join(f"{t} s" for t in TAUS) + " | median signed s |", "|---|" + "---|" * len(TAUS) + "---|"]
        for a, nm in (("rule", "matching rule on the log (E175)"), ("reader", "K2 v3 reader (dev38_clean bitsw)")):
            e = [T[a][i] - au[i] for i in ids if T[a][i] is not None]
            L.append(f"| {nm} | " + " | ".join(str(sum(hit(a, i, t) for i in ids)) for t in TAUS) + f" | {np.median(e):+.1f} |")
        L.append("")
    ids = [i for i in au if clips[i]["part"] == "B"]
    vids = sorted({qs[i]["video"] for i in ids})
    d = [np.mean([hit("rule", i, 10) - hit("reader", i, 10) for i in ids if qs[i]["video"] == v]) for v in vids]
    p = signflip(d)
    h3 = [sum(hit(a, i, 3) for i in ids) for a in ("rule", "reader")]
    h10 = [sum(hit(a, i, 10) for i in ids) for a in ("rule", "reader")]
    ok = h3[0] > h3[1] and h10[0] > h10[1] and p < 0.05
    L += [f"Part B: 3 s {h3[0]} vs {h3[1]}, 10 s {h10[0]} vs {h10[1]}; videos win / loss / tie {sum(x > 0 for x in d)} / {sum(x < 0 for x in d)} / "
          f"{sum(x == 0 for x in d)}; sign-flip p = {p:.3f}.", "",
          f"Rule (EXPERIMENTS.md E175, fixed before): the rule dates better than the reader if it has more hits at 3 and 10 s with p < 0.05: "
          f"{'met' if ok else 'not met'}."]
    Path("results/understanding/e175_when_match.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
