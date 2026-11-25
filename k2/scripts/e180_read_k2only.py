"""E180: the 9B reads K2-alone's live log (E179) as E178 read its live log (k2/EXPERIMENTS.md E180). No API.

(b) *When* answers (never-unknown, `bitsw`) against the author's onsets, Part B; (c) the legacy understanding score
(one question per call, `bits`), E179 vs E178, paired video bootstrap (2,000). Writes results/understanding/e180_read_k2only.md.
Usage: uv run python scripts/e180_read_k2only.py
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e178_live_free import M, VIDS  # noqa: E402
from e174_onset_rescore import TAUS  # noqa: E402
from k2_bench.paths import RUNS  # noqa: E402
from k2_bench.understanding import parse_mmss, questions, summarise  # noqa: E402
from onset_author_check import EXCLUDE, LAB  # noqa: E402

RUNS_ = {"e179_live": "K2 alone, live (E179)", "e178_live": "K2 + tracker, live (E178)", "dev38_clean": "simulation (dev38_clean)"}


def main():
    clips = {c["id"]: c for c in LAB["clips"]}
    au = {i: v["t"] for i, v in LAB["labels"].items() if v["t"] is not None and not v["absent"] and i not in EXCLUDE}
    qs = {q["qid"]: q for q in questions("dev")}
    ids = [i for i in au if clips[i]["part"] == "B"]
    L = ["# E180 — the 9B reads K2-alone's live log (E179)", "", "## (b) *When* answers against onsets, Part B (26)", "",
         "| Memory | " + " | ".join(f"{t} s" for t in TAUS) + " |", "|---|" + "---|" * len(TAUS)]
    w = {}
    for run, nm in RUNS_.items():
        T = {}
        for i in ids:
            a = json.loads((RUNS / run / M / f"{qs[i]['video']}.understanding.Lqwen359bmlx4bitsw.json").read_text())["answers"].get(i) or {}
            T[i] = parse_mmss(a.get("time")) or parse_mmss(a.get("answer"))
        row = [sum(T[i] is not None and abs(T[i] - au[i]) <= t for i in ids) for t in TAUS]
        w[run] = row[TAUS.index(10)]
        L.append(f"| {nm} | " + " | ".join(map(str, row)) + " |")
    allq = [q for q in questions("dev") if q["video"] in VIDS]
    res = {run: {v: json.loads((RUNS / run / M / f"{v}.understanding.Lqwen359bmlx4bits.json").read_text()) for v in VIDS} for run in RUNS_}
    s = {run: summarise(allq, res[run]) for run in res}
    picks = np.random.default_rng(0).choice(VIDS, (2000, len(VIDS)), replace=True)

    def u(run, p):
        return summarise([q for q in allq if q["video"] in set(p)], {v: res[run][v] for v in set(p)})["understanding"]
    d = [u("e179_live", p) - u("e178_live", p) for p in picks]
    lo, hi = np.percentile(d, [2.5, 97.5])
    L += ["", "## (c) Legacy understanding (recipe-step questions; 9B, one question per call)", "",
          "| Memory | understanding | now | when ±10 s (annotation) | order | presence | error |", "|---|---|---|---|---|---|---|"]
    for run, nm in RUNS_.items():
        x = s[run]
        L.append(f"| {nm} | {x['understanding']:.1%} | {x['now']:.1%} | {x['when_10s']:.1%} | {x['order']:.1%} | {x['presence']:.1%} | {x['error']:.1%} |")
    diff = s["e179_live"]["understanding"] - s["e178_live"]["understanding"]
    ok1, ok2 = diff >= -0.08, w["e179_live"] >= w["e178_live"] - 3
    L += ["", f"E179 − E178 (understanding): {diff * 100:+.1f} (95 % interval {lo * 100:+.1f} … {hi * 100:+.1f}; 2,000 video resamples).", "",
          f"Rule (EXPERIMENTS.md E180, fixed before): K2 alone's live log reads as well as E178's if (i) understanding ≥ E178's − 8 points "
          f"({'yes' if ok1 else 'no'}) and (ii) *when* within 10 s of the onset (Part B) ≥ E178's − 3 ({w['e179_live']} vs {w['e178_live']}: "
          f"{'yes' if ok2 else 'no'}): {'met' if ok1 and ok2 else 'not met'}."]
    Path("results/understanding/e180_read_k2only.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
