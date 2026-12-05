"""FU25: the omission-alert look as a contrast, not a yes / no (k2/EXPERIMENTS.md FU25).

FU16 / FU21: the look's failures are confident yeses (P 0.76 to 0.83) on look-alike work before the step is done. Here,
for each alert's named parent p, at FU16's most-yes window (same wording), the 4B chooses between A) p and B) the step
the live fine log shows in that window (or "something else, not that step" if the log shows none or shows p). Parent
score = P(A) / (P(A) + P(B)) (first token); alert keep score = 1 − the minimum over its parents; FU16's held-out-by-video
threshold. A is listed first in every question (fixed).
`look` (GPU, queued by the K2 session; E125_PROMPT=1|2|3 = the wording, as FU16): data/runs/fu25_contrast{_pN}.json.
`dry`: counts and three example questions (CPU). `score` (CPU): the three wordings against FU16.
Usage: [E125_PROMPT=2|3] uv run python scripts/fusion/fu25_contrast.py look | dry | score
"""
import json
import sys
from pathlib import Path

sys.path[:0] = ["src", "scripts", "scripts/fusion"]
import fu_cache  # noqa: E402

fu_cache.install()  # the live fine log once, cached (fu_cache.py)
import e125_onset_look as ol  # noqa: E402 (sets E107_K=3; reads E125_PROMPT)
from e172_error_pyes import ids  # noqa: E402
from fu13_alert_look import DEV, STRIDE, fine_logs  # noqa: E402
from fu16_review import alerts  # noqa: E402
from fu19_ensemble import RUNS, W, score  # noqa: E402

SUF = "" if ol.PW == "1" else f"_p{ol.PW}"
OTHER = "something else, not that step"


def ask(p, c):
    if ol.PW == "3":
        return (f"A cooking video, filmed from the cook's eyes: 3 of its frames are attached, in order. Which of these is "
                f"the cook doing in these frames? A) \"{p}\" B) \"{c}\". Answer only A or B.")
    if ol.PW == "2":
        return (f"Three frames from a first-person cooking video follow, oldest first. Is the person working on A) \"{p}\" "
                f"or B) \"{c}\"? Reply with A or B only.")
    return (f"These 3 frames, in time order, are from an egocentric cooking video. Which is the person doing: A) \"{p}\" "
            f"or B) \"{c}\"? Answer only A or B.")


def questions(suf=SUF):
    """(qid, parent) → (video, window start, the contrast step c) at FU16's most-yes window under this wording."""
    A = alerts()
    logs, _ = fine_logs()
    got = json.loads((RUNS / f"fu16_alert_pyes{suf}.json").read_text())
    Q = {}
    for v in DEV:
        for a in A[v]:
            qid = f"{v}@{a['t']}"
            ts = list(range(int(a["t"]) - 3, -1, -STRIDE))
            for p in a["missing"]:
                ps = got[qid][p]
                if not ps:
                    continue
                t = ts[max(range(len(ps)), key=ps.__getitem__)]
                seg = [s["text"] for s in logs[v] if s["t_start"] < t + 3 and s["t_end"] > t]
                c = str(seg[0]) if seg and str(seg[0]) != p else OTHER
                Q[f"{qid}|{p}"] = (v, t, c)
    return Q


def look():
    from e107_error_look import frames
    from e172_error_pyes import p_yes
    from k2_bench.models import load_model
    out = RUNS / f"fu25_contrast{SUF}.json"
    Q = questions()
    m = load_model("qwen35_4b_mlx4", "mps")
    tok = getattr(m.processor, "tokenizer", m.processor)
    ai, bi = ids(tok, ("A", " A")), ids(tok, ("B", " B"))
    got = json.loads(out.read_text()) if out.exists() else {}
    for v in DEV:
        mine = {k: x for k, x in Q.items() if x[0] == v and k not in got}
        if not mine:
            continue
        fr = frames(v, {(t, t + 3) for _, t, _ in mine.values()})
        for k, (_, t, c) in mine.items():
            p = k.split("|", 1)[1]
            pr = m._template(m.processor, m.config, ask(p, c), num_images=3, enable_thinking=False)
            got[k] = p_yes(m, pr, fr[(t, t + 3)], ai, bi)[0]  # P(A) / (P(A) + P(B))
        out.write_text(json.dumps(got, indent=1))
        print(v, len(mine), "contrast looks", flush=True)
    print("== done", flush=True)


def dry():
    Q = questions()
    print(len(Q), "contrast looks;", sum(c == OTHER for _, _, c in Q.values()), "against 'something else'")
    for k, (v, t, c) in list(Q.items())[:3]:
        print(k, t, "|", ask(k.split("|", 1)[1], c))


def main_score():
    A = alerts()
    logs, _ = fine_logs()
    mins = sum((max(s["t_end"] for s in logs[v]) - min(s["t_start"] for s in logs[v])) / 60 for v in DEV)
    al = [{**a, "qid": f"{v}@{a['t']}", "video": v, "gold": "yes" if a["true"] else "no"} for v in DEV for a in A[v]]
    raw_true = sum(a["true"] for a in al)
    L = ["# FU25: the omission-alert look as a contrast (A: the missing step, B: what the fine log shows), CaptainCook4D dev", "",
         f"{len(al)} alerts ({raw_true} true), {mins:.0f} min; truth objective (annotated starts).", "",
         "| Wording | FU16: true kept, false / 10 min, AUROC | FU25: true kept, false / 10 min, AUROC | better |", "|---|---|---|---|"]
    wins = 0
    for w, suf in W.items():
        G = json.loads((RUNS / f"fu16_alert_pyes{suf}.json").read_text())
        C = json.loads((RUNS / f"fu25_contrast{suf}.json").read_text())
        win = {a["qid"]: {p: [C[f"{a['qid']}|{p}"]] if f"{a['qid']}|{p}" in C else [] for p in a["missing"]} for a in al}
        r0, r1 = score(al, mins, G), score(al, mins, win)
        better = r1["true"] > r0["true"] and r1["fa10"] <= r0["fa10"] + 1e-9
        wins += better
        L.append(f"| {w} | {r0['true']}, {r0['fa10']:.2f}, {r0['auroc']:.3f} | {r1['true']}, {r1['fa10']:.2f}, {r1['auroc']:.3f} | "
                 f"{'yes' if better else 'no'} |")
    L += ["", f"Rule (EXPERIMENTS.md FU25, fixed before): in ≥ 2 of 3 wordings more true alerts kept at no more false alerts "
          f"per 10 min than FU16's look: {'met' if wins >= 2 else 'not met'} ({wins} of 3)."]
    Path("results/fusion/fu25_contrast.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    {"look": look, "dry": dry, "score": main_score}[sys.argv[1]]()
