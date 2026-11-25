"""E176: the *now* judges checked against the author's E102 ticks, and a judge from another model family
(k2/EXPERIMENTS.md E176). No API; local judge (K2_READER).

E102's answers (the fine log's sub-step by rule; the 9B reader on `e100c_fine`) were judged by the 9B (E102) and the 4B
(E102b), both the reader's own family. Here the judge in K2_READER (Gemma 4 E4B) scores the same answers with E102's
protocol (`JUDGE`, per video, one call per answer set). Each judge is compared with the author's ticks on the 42 E102
review clips (`data/author/e102_review.json`; unsure clips left out): right = score ≥ 1 (and, reported, = 2).
Percent agreement and Cohen's κ per judge; rule − reader on all 161 under each judge (paired video bootstrap, 10,000,
seed 0); prediction-powered estimates (PPI, the review clips as the human sample; reported, not tested).
`--stub`: the new judge = the 9B's stored scores (its row must equal the 9B's).
Writes data/runs/e176_judge.json and results/understanding/e176_judge_check.md.
Usage: K2_READER=local:lmstudio-community/gemma-4-E4B-it-MLX-4bit uv run python scripts/e176_judge_check.py [--stub]
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from k2_bench.understanding import JUDGE, _chat, parse_json_list, questions  # noqa: E402

RUNS, M = Path("data/runs"), "qwen35_4b_mlx4"
OUT = RUNS / "e176_judge.json"
SRC = {"rule": "fine step log by rule", "reader on e100c_fine": "reader on the memory"}


def kappa(a, b):
    a, b = np.array(a, bool), np.array(b, bool)
    po = np.mean(a == b)
    pe = a.mean() * b.mean() + (1 - a.mean()) * (1 - b.mean())
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def main(stub):
    rule = json.load(open(RUNS / "e102_now_rule.json"))
    vids = sorted(rule["answers"])
    qs = [q for q in questions("dev") if q["type"] == "now" and q["video"] in vids]
    ans = {"rule": rule["answers"],
           "reader on e100c_fine": {v: json.load(open(RUNS / "e100c_fine" / M / f"{v}.understanding.Lqwen359bmlx4bits.json"))["answers"] for v in vids}}
    b = json.load(open(RUNS / "e102b_judge.json"))
    J = {"9B (E102; reader's family)": {"rule": rule["judged"], "reader on e100c_fine": None}, "4B (E102b; reader's family)": b}
    r9 = {"rule": rule["judged"]}
    # the 9B's judgement of the reader on e100c_fine is E102's comparison arm
    r9["reader on e100c_fine"] = {v: json.load(open(RUNS / "e100c_fine" / M / f"{v}.understanding.Lqwen359bmlx4bits.json")).get("judged", {}) for v in vids}
    J["9B (E102; reader's family)"] = r9
    if stub:
        new = r9
    else:
        new = json.loads(OUT.read_text()) if OUT.exists() else {}
        for k, A in ans.items():
            new.setdefault(k, {})
            for v in vids:
                if v in new[k]:
                    continue
                items = "\n".join(f"{q['qid']}: GOLD: {q['gold']} | ANSWER: {(A[v].get(q['qid']) or {}).get('answer', 'unknown')}"
                                  for q in qs if q["video"] == v)
                new[k][v] = {j.get("qid"): j for j in parse_json_list(_chat(JUDGE.format(items=items))) if isinstance(j, dict)}
                OUT.write_text(json.dumps(new, indent=1))
                print(k, v, len(new[k][v]), "judged", flush=True)
    J["Gemma 4 E4B (other family; E176)" + (" STUB = 9B" if stub else "")] = new
    R = json.load(open("data/author/e102_review.json"))["labels"]
    C = {c["id"]: c for c in json.load(open("results/understanding/e102_review_clips.json"))}

    def ticked(i, src):
        return any(R[i]["ok"].get(o["src"]) for o in C[i]["options"] if src in o["src"].split(" + "))
    items = [(i, k) for i in R if not R[i]["unsure"] for k in SRC]

    def score(Jk, k, i):
        s = (Jk.get(k) or {}).get(i.split("/")[0], {}).get(i)
        return None if not s or "score" not in s else int(s["score"])
    L = ["# E176 — the *now* judges against the author's E102 ticks", "",
         f"{len(items)} author-labelled answers ({len(items) // 2} clips × rule and reader; unsure clips left out). "
         "Right by the judge = score ≥ 1 (strict: = 2). Objective comparison with one annotator.", "",
         "| Judge | scored | agreement (≥ 1) | κ (≥ 1) | agreement (= 2) | κ (= 2) | judge says right / author says right |",
         "|---|---|---|---|---|---|---|"]
    res = {}
    for name, Jk in J.items():
        rows = [(score(Jk, k, i), ticked(i, SRC[k])) for i, k in items]
        rows = [(s, t) for s, t in rows if s is not None]
        a1 = [s >= 1 for s, _ in rows]
        a2 = [s == 2 for s, _ in rows]
        t = [x for _, x in rows]
        res[name] = kappa(a1, t)
        L.append(f"| {name} | {len(rows)} | {np.mean(np.array(a1) == t):.0%} | {kappa(a1, t):.2f} | {np.mean(np.array(a2) == t):.0%} | "
                 f"{kappa(a2, t):.2f} | {sum(a1)} / {sum(t)} |")
    L += ["", "## *Now* on all 161 under each judge (score / 2, as E102)", "", "| Judge | rule | reader | rule − reader (95 % interval, videos resampled) |", "|---|---|---|---|"]
    picks = np.random.default_rng(0).choice(vids, (10000, len(vids)), replace=True)
    for name, Jk in J.items():
        def per(k):
            return {v: [score(Jk, k, q["qid"]) or 0 for q in qs if q["video"] == v] for v in vids}
        pr, pd = per("rule"), per("reader on e100c_fine")
        m = lambda P, vs: np.mean([x / 2 for v in vs for x in P[v]])
        d = [m(pr, p) - m(pd, p) for p in picks]
        lo, hi = np.percentile(d, [2.5, 97.5])
        L.append(f"| {name} | {m(pr, vids):.1%} | {m(pd, vids):.1%} | {(m(pr, vids) - m(pd, vids)) * 100:+.1f} ({lo * 100:+.1f} … {hi * 100:+.1f}) |")
    # PPI with the new judge (binary right = score >= 1), the 42 clips as the human sample
    name = list(J)[-1]
    L += ["", f"## Prediction-powered estimate (judge: {name}; reported, not tested)", ""]
    for k in SRC:
        f_all = [1.0 if (score(J[name], k, q["qid"]) or 0) >= 1 else 0.0 for q in qs]
        lab = [(1.0 if (score(J[name], k, i) or 0) >= 1 else 0.0, float(ticked(i, SRC[k]))) for i, kk in items if kk == k]
        rect = np.mean([f - y for f, y in lab])
        L.append(f"- {k}: judge {np.mean(f_all):.1%}; author on the {len(lab)} {np.mean([y for _, y in lab]):.1%}; PPI {np.mean(f_all) - rect:.1%} "
                 "(the review page's sample, not a uniform draw of the 161).")
    k9 = res["9B (E102; reader's family)"]
    kn = res[name]
    ok = kn >= k9 and kn >= 0.4
    L += ["", f"Rule (EXPERIMENTS.md E176, fixed before): the other-family judge replaces the 9B for *now* if its κ (≥ 1) is at least "
          f"the 9B's and ≥ 0.40: {kn:.2f} vs {k9:.2f}: {'met' if ok else 'not met'}."]
    if not stub:
        Path("results/understanding/e176_judge_check.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main("--stub" in sys.argv)
