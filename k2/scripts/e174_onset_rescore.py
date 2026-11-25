"""E174: past K2 decisions re-scored against the author's step onsets (k2/EXPERIMENTS.md E174). No model; CPU.

(a) stored *when* answers, (b) the gate's event forwards, (c) the recipe-free ACTION log itself (L1, no reader), each
against the author's onsets (`data/author/onset_annotation.json`) over a tolerance curve; Part B (unfiltered) primary.
Paired by video, exact sign-flip test. Writes results/understanding/e174_onset_rescore.md.
Usage: uv run python scripts/e174_onset_rescore.py
"""
import itertools
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from k2_bench.understanding import parse_mmss, questions  # noqa: E402
from onset_author_check import EXCLUDE, LAB, starts  # noqa: E402

RUNS = Path("data/runs")
TAUS = (1, 2, 3, 5, 10)
READS = {"K2 v3 recipe-free, never-unknown (dev38_clean bitsw)": ("dev38_clean", "Lqwen359bmlx4bitsw"),
         "K2 v3 recipe-free, unknown allowed (dev38_clean bits)": ("dev38_clean", "Lqwen359bmlx4bits"),
         "live triggered memory (e93_live bitsw; Fusion schedule)": ("e93_live", "Lqwen359bmlx4bitsw"),
         "fine log in the memory (e100c_fine bitsw; Fusion)": ("e100c_fine", "Lqwen359bmlx4bitsw")}
CLASSES = {"cut": ["chop", "cut", "mince", "slice", "dice"], "whisk": ["whisk", "beat"],
           "stir": ["stir", "mix", "saute", "scramble"], "add": ["add", "put", "sprinkle", "season", "scoop"],
           "pour": ["pour"], "crack": ["crack"], "peel": ["peel"], "wash": ["wash", "rinse"], "take": ["take", "grab"]}
LENIENT = {"whisk": {"whisk", "stir"}, "stir": {"whisk", "stir"}, "add": {"add", "pour"}, "pour": {"add", "pour"}}
OBS = {"cutting": "cut", "whisking": "whisk", "stirring": "stir", "mixing": "stir", "adding": "add", "putting": "add",
       "pouring": "pour", "cracking": "crack", "peeling": "peel", "washing": "wash", "taking": "take"}


def step_class(text):
    w = re.findall(r"[a-z]+", text.lower())
    if w[:2] == ["keep", "mixing"]:
        return "stir"
    for x in w[:3]:  # "Slowly pour …", "1 …" (the verb within the first words)
        for c, vs in CLASSES.items():
            if x in vs:
                return c
    return None


def obs_class(text):
    v = re.findall(r"[a-z]+", text.lower())
    return OBS.get(v[0]) if v else None


def signflip(d):
    d = np.array(d, float)
    obs = abs(d.mean())
    sums = [abs((d * s).mean()) for s in itertools.product((1, -1), repeat=len(d))]
    return float(np.mean([x >= obs - 1e-12 for x in sums]))


def wilson(k, n, z=1.96):
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return c - h, c + h


def main():
    clips = {c["id"]: c for c in LAB["clips"]}
    au = {i: v["t"] for i, v in LAB["labels"].items() if v["t"] is not None and not v["absent"] and i not in EXCLUDE}
    qs = {q["qid"]: q for q in questions("dev")}
    S = starts()
    T = {}  # arm -> qid -> time or None
    T["dataset annotation (preparation start)"] = {i: qs[i]["t"] for i in au}
    for arm, (run, suf) in READS.items():
        T[arm] = {}
        for i in au:
            p = RUNS / run / "qwen35_4b_mlx4" / f"{qs[i]['video']}.understanding.{suf}.json"
            a = json.loads(p.read_text())["answers"].get(i) or {} if p.exists() else {}
            T[arm][i] = parse_mmss(a.get("time")) or parse_mmss(a.get("answer"))
    T["K2 v4 by rule (log's first segment, else reader; Fusion)"] = {i: S[i]["K2 v4 (log's first segment, else reader)"] for i in au}
    T["E125 onset look (Fusion)"] = {i: S[i]["E125 (onset look, else reader)"] for i in au}

    def hit(arm, i, tau):
        return T[arm][i] is not None and abs(T[arm][i] - au[i]) <= tau

    L = ["# E174 — past K2 decisions re-scored against the author's step onsets", "",
         f"{len(au)} usable onsets ({sum(clips[i]['part'] == 'B' for i in au)} in Part B, unfiltered; primary). Objective "
         "against one annotator (AUTHOR_REVIEW.md §10). Exploratory: see EXPERIMENTS.md E174's disclosure.", ""]
    for part, name in (("B", "Part B (26, primary)"), (None, "All 42")):
        ids = [i for i in au if part is None or clips[i]["part"] == part]
        L += [f"## (a) *When* answers, {name}: hits within τ s", "",
              "| Answer | answered | " + " | ".join(f"{t} s" for t in TAUS) + " | median signed s |", "|---|---" + "|---" * len(TAUS) + "|---|"]
        for arm in T:
            e = [T[arm][i] - au[i] for i in ids if T[arm][i] is not None]
            L.append(f"| {arm} | {len(e)} / {len(ids)} | " + " | ".join(str(sum(hit(arm, i, t) for i in ids)) for t in TAUS)
                     + f" | {np.median(e):+.1f} |" if e else f"| {arm} | 0 / {len(ids)} |")
        L.append("")
    # decisions
    ids = [i for i in au if clips[i]["part"] == "B"]
    vids = sorted({qs[i]["video"] for i in ids})
    dec = [("(1) K2 v4 *when* by rule (E100 / E106)", "K2 v4 by rule (log's first segment, else reader; Fusion)",
            "K2 v3 recipe-free, never-unknown (dev38_clean bitsw)"),
           ("(2) never-unknown (E88)", "K2 v3 recipe-free, never-unknown (dev38_clean bitsw)", "K2 v3 recipe-free, unknown allowed (dev38_clean bits)"),
           ("(3) E125's onset look", "E125 onset look (Fusion)", "K2 v4 by rule (log's first segment, else reader; Fusion)")]
    L += ["## Decisions (Part B; decided arm vs the alternative; paired by video, exact sign-flip)", "",
          "| Decision | 3 s: decided / other | 10 s: decided / other | videos win / loss / tie (10 s) | sign-flip p (10 s) | reading |",
          "|---|---|---|---|---|---|"]
    verdicts = {}
    for name, a, b in dec:
        h3 = [sum(hit(x, i, 3) for i in ids) for x in (a, b)]
        h10 = [sum(hit(x, i, 10) for i in ids) for x in (a, b)]
        d = [np.mean([hit(a, i, 10) - hit(b, i, 10) for i in ids if qs[i]["video"] == v]) for v in vids]
        p = signflip(d)
        w, lo, ti = sum(x > 0 for x in d), sum(x < 0 for x in d), sum(x == 0 for x in d)
        r = ("supported" if h3[0] > h3[1] and h10[0] > h10[1] and p < 0.05 else
             "reversed" if h3[0] < h3[1] and h10[0] < h10[1] and p < 0.05 else "not supported")
        verdicts[name] = r
        L.append(f"| {name} | {h3[0]} / {h3[1]} | {h10[0]} / {h10[1]} | {w} / {lo} / {ti} | {p:.3f} | {r} |")
    rng = np.random.default_rng(0)
    dur = {}
    gate = {}
    for v in {qs[i]["video"] for i in au}:
        g = json.loads((RUNS / "dev38" / "gate" / f"{v}.json").read_text())
        gate[v] = np.array([t for t, r in zip(g["signals"]["t"], g["reasons"]) if r in ("depth", "settle", "first")])
        dur[v] = g["signals"]["t"][-1]
    rnd = {i: rng.uniform(0, dur[qs[i]["video"]], 200) for i in au}
    L += ["", "## (b) Gate: an event-driven forward within ±Δ s (all 42)", "",
          "| Events | ±1 s | ±2 s | ±3 s |", "|---|---|---|---|"]
    near = lambda v, t, d: bool(len(gate[v]) and np.min(np.abs(gate[v] - t)) <= d)
    for nm, f in (("author onsets", lambda i, d: near(qs[i]["video"], au[i], d)),
                  ("annotated starts", lambda i, d: near(qs[i]["video"], qs[i]["t"], d))):
        L.append(f"| {nm} | " + " | ".join(f"{sum(f(i, d) for i in au)} / {len(au)}" for d in (1, 2, 3)) + " |")
    L.append("| random times (mean of 200 per onset) | " + " | ".join(
        f"{np.mean([np.mean([near(qs[i]['video'], t, d) for t in rnd[i]]) for i in au]) * len(au):.1f} / {len(au)}" for d in (1, 2, 3)) + " |")
    k2 = sum(near(qs[i]["video"], au[i], 2) for i in au)
    ch2 = np.mean([np.mean([near(qs[i]["video"], t, 2) for t in rnd[i]]) for i in au])
    lo, hi = wilson(k2, len(au))
    L += ["", f"Lift at ±2 s over random: {k2 / len(au) - ch2:+.1%} (onset hit rate {k2 / len(au):.0%}, Wilson {lo:.0%} … {hi:.0%}; random {ch2:.0%})."]
    # L1
    mem = {v: [(e["t_start"], obs_class(e["text"])) for e in json.loads((RUNS / "dev38_clean" / "qwen35_4b_mlx4" / f"{v}.memory.json").read_text())["tracks"]["action"]]
           for v in {qs[i]["video"] for i in au}}
    cls = {i: step_class(re.search(r'"(.+)"', clips[i]["question"])[1]) for i in au}
    obsv = [i for i in au if cls[i]]

    def l1(v, t, c, tau, len_):
        ok = LENIENT.get(c, {c}) if len_ else {c}
        return any(abs(s - t) <= tau and o in ok for s, o in mem[v])
    L += ["", "## (c) L1: the recipe-free ACTION log itself (no reader), all 42", "",
          f"{len(obsv)} onsets whose step verb is in the observer's list; {len(au) - len(obsv)} not observable by verb "
          f"({', '.join(sorted({re.search(chr(34) + '(.+)' + chr(34), clips[i]['question'])[1].split()[0] for i in au if not cls[i]}))}).", "",
          "| Match | " + " | ".join(f"{t} s" for t in TAUS) + " | random times, 5 s |", "|---|" + "---|" * len(TAUS) + "---|"]
    l1res = {}
    for len_ in (False, True):
        row = [sum(l1(qs[i]["video"], au[i], cls[i], t, len_) for i in obsv) for t in TAUS]
        ch = np.mean([np.mean([l1(qs[i]["video"], t, cls[i], 5, len_) for t in rnd[i]]) for i in obsv])
        l1res[len_] = (row[TAUS.index(5)], ch)
        L.append(f"| {'lenient (whisk = stir, add = pour)' if len_ else 'strict verb class'} | " + " | ".join(f"{x} / {len(obsv)}" for x in row)
                 + f" | {ch * len(obsv):.1f} / {len(obsv)} |")
    k5, ch5 = l1res[False]
    lo, hi = wilson(k5, len(obsv))
    L += ["", f"Strict, τ = 5 s: lift over random {k5 / len(obsv) - ch5:+.1%} (hit rate {k5 / len(obsv):.0%}, Wilson {lo:.0%} … {hi:.0%}; random {ch5:.0%}).",
          "", "Rule (EXPERIMENTS.md E174, fixed before): decisions are supported / reversed / not supported as in the table; "
          "gate and L1 track onsets if the lift's interval excludes 0 (hit-rate interval above the random rate). Exploratory (one annotator, n = 26 / 42)."]
    Path("results/understanding/e174_onset_rescore.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    print(verdicts)


if __name__ == "__main__":
    main()
