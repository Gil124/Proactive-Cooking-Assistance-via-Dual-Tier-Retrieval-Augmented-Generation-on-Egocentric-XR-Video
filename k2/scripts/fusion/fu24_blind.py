"""FU24: the omission-alert look calibrated by a content-free pass (Calibrate Before Use) (k2/EXPERIMENTS.md FU24).

FU16's question for each named parent step, asked once per wording over 3 black frames (the size of FU16's frames):
P_blind(yes) is the question's own lean to yes. Each window's score becomes sigmoid(logit P(yes) − logit P_blind(yes));
then FU16's keep score and held-out-by-video threshold, unchanged.
`look` (GPU, queued by the K2 session; E125_PROMPT=1|2|3 selects the wording as in FU16): writes data/runs/fu24_blind{_pN}.json.
`dry`: the number of questions. `score` (CPU): all three wordings against FU16; writes results/fusion/fu24_blind.md.
Usage: [E125_PROMPT=2|3] uv run python scripts/fusion/fu24_blind.py look | dry | score
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = ["src", "scripts", "scripts/fusion"]
import e125_onset_look as ol  # noqa: E402 (reads E125_PROMPT)
from e172_error_pyes import NO, YES, ids, p_yes  # noqa: E402
from fu16_review import alerts  # noqa: E402
from fu19_ensemble import RUNS, W, logit, score  # noqa: E402
from fu13_alert_look import DEV, fine_logs  # noqa: E402

SIZE = (448, 252)  # FU16's frames: 640 × 360 video resized to 448 wide (e107_error_look.WIDTH)


def parents_named():
    A = alerts()
    return sorted({p for v in DEV for a in A[v] for p in a["missing"]})


def look():
    from PIL import Image
    from k2_bench.models import load_model
    out = RUNS / f"fu24_blind{'' if ol.PW == '1' else '_p' + ol.PW}.json"
    m = load_model("qwen35_4b_mlx4", "mps")
    tok = getattr(m.processor, "tokenizer", m.processor)
    yi, ni = ids(tok, YES), ids(tok, NO)
    black = [Image.new("RGB", SIZE)] * 3
    got = {}
    for p in parents_named():
        pr = m._template(m.processor, m.config, ol.ask(p), num_images=3, enable_thinking=False)
        got[p] = p_yes(m, pr, black, yi, ni)[0]
        print(p, round(got[p], 3), flush=True)
    out.write_text(json.dumps(got, indent=1))
    print("== done", flush=True)


def main_score():
    A = alerts()
    logs, _ = fine_logs()
    mins = sum((max(s["t_end"] for s in logs[v]) - min(s["t_start"] for s in logs[v])) / 60 for v in DEV)
    al = [{**a, "qid": f"{v}@{a['t']}", "video": v, "gold": "yes" if a["true"] else "no"} for v in DEV for a in A[v]]
    raw_true = sum(a["true"] for a in al)
    L = ["# FU24: the omission-alert look calibrated by a content-free (black-frame) pass (CaptainCook4D dev; truth objective)", "",
         f"{len(al)} alerts ({raw_true} true), {mins:.0f} min. Window score = sigmoid(logit P(yes) − logit P_blind(yes)).", "",
         "| Wording | P_blind(yes) range | FU16: true kept, false / 10 min, AUROC | FU24: true kept, false / 10 min, AUROC | better |",
         "|---|---|---|---|---|"]
    wins = 0
    for w, suf in W.items():
        G = json.loads((RUNS / f"fu16_alert_pyes{suf}.json").read_text())
        B = json.loads((RUNS / f"fu24_blind{suf}.json").read_text())
        C = {q: {p: list(1 / (1 + np.exp(-(logit(xs) - logit(B[p]))))) if xs else [] for p, xs in d.items()} for q, d in G.items()}
        r0, r1 = score(al, mins, G), score(al, mins, C)
        better = r1["true"] > r0["true"] and r1["fa10"] <= r0["fa10"] + 1e-9
        wins += better
        L.append(f"| {w} | {min(B.values()):.2f} … {max(B.values()):.2f} | {r0['true']}, {r0['fa10']:.2f}, {r0['auroc']:.3f} | "
                 f"{r1['true']}, {r1['fa10']:.2f}, {r1['auroc']:.3f} | {'yes' if better else 'no'} |")
    L += ["", f"Rule (EXPERIMENTS.md FU24, fixed before): in ≥ 2 of 3 wordings more true alerts kept at no more false alerts "
          f"per 10 min: {'met' if wins >= 2 else 'not met'} ({wins} of 3)."]
    Path("results/fusion/fu24_blind.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    {"look": look, "dry": lambda: print(len(parents_named()), "questions per wording"), "score": main_score}[sys.argv[1]]()
