"""FU30: the confirming look's doubtful window seen wider: 6 frames over 12 s instead of 3 over 3 s (k2/EXPERIMENTS.md FU30).

FU21 / FU24 / FU25 / FU29: the look's wrong yeses are confident and repeat across windows; scoring fixes fail, so this
changes what the model sees. For each alert's named parent p, at FU16's most-yes window [t, t + 3] (same wording), FU16's
question is asked again over 6 frames spanning the 12 s that end at min(t + 7.5, the alert time) (live: nothing after the
alert). Parent score = that P(yes), in place of FU16's maximum; keep score, held-out threshold and alerts unchanged.
`look` (GPU, queued by the K2 session; E125_PROMPT=1|2|3 as FU16): data/runs/fu30_wide{_pN}.json.
`dry`: counts and questions (CPU). `score` (CPU): the three wordings against FU16.
Usage: [E125_PROMPT=2|3] uv run python scripts/fusion/fu30_wide.py look [--smoke] | dry | score
"""
import json
import sys
from pathlib import Path

sys.path[:0] = ["src", "scripts", "scripts/fusion"]
import fu_cache  # noqa: E402

fu_cache.install()
import e125_onset_look as ol  # noqa: E402 (sets E107_K=3; reads E125_PROMPT)
from e172_error_pyes import NO, YES, ids  # noqa: E402
from fu13_alert_look import DEV, STRIDE, fine_logs  # noqa: E402
from fu16_review import alerts  # noqa: E402
from fu19_ensemble import RUNS, W, mean_win, score  # noqa: E402

SUF = "" if ol.PW == "1" else f"_p{ol.PW}"
SPAN, NF = 12.0, 6


def ask(step):
    return ol.ask(step).replace("3 of its frames", "6 of its frames").replace("Three frames", "Six frames").replace("These 3 frames", "These 6 frames")


def questions(suf=SUF):
    """qid|parent → (video, (start, end)) of the wide view around FU16's most-yes window under this wording."""
    A = alerts()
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
                end = min(t + 7.5, float(a["t"]))
                Q[f"{qid}|{p}"] = (v, (max(0.0, end - SPAN), end))
    return Q


def look():
    import e107_error_look as el
    from e172_error_pyes import p_yes
    from k2_bench.models import load_model
    el.K = NF
    smoke = "--smoke" in sys.argv
    out = RUNS / f"fu30_wide{SUF}{'_smoke' if smoke else ''}.json"
    Q = questions()
    if smoke:  # 4 looks of the first video, own file
        Q = dict(list(Q.items())[:4])
    m = load_model("qwen35_4b_mlx4", "mps")
    tok = getattr(m.processor, "tokenizer", m.processor)
    yi, ni = ids(tok, YES), ids(tok, NO)
    got = json.loads(out.read_text()) if out.exists() else {}
    for v in DEV:
        mine = {k: x for k, x in Q.items() if x[0] == v and k not in got}
        if not mine:
            continue
        fr = frames_of(el, v, {w for _, w in mine.values()})
        for k, (_, w) in mine.items():
            ims = fr[w]
            pr = m._template(m.processor, m.config, ask(k.split("|", 1)[1]), num_images=len(ims), enable_thinking=False)
            got[k] = p_yes(m, pr, ims, yi, ni)[0]
        out.write_text(json.dumps(got, indent=1))
        print(v, len(mine), "wide looks", flush=True)
    print("== done", flush=True)


def frames_of(el, v, wins):
    return el.frames(v, wins)


def wide(G, C):
    return {q: {p: [C[f"{q}|{p}"]] if f"{q}|{p}" in C else list(xs) for p, xs in d.items()} for q, d in G.items()}


def main_score():
    A = alerts()
    logs, _ = fine_logs()
    mins = sum((max(s["t_end"] for s in logs[v]) - min(s["t_start"] for s in logs[v])) / 60 for v in DEV)
    al = [{**a, "qid": f"{v}@{a['t']}", "video": v, "gold": "yes" if a["true"] else "no"} for v in DEV for a in A[v]]
    G = {w: json.loads((RUNS / f"fu16_alert_pyes{s}.json").read_text()) for w, s in W.items()}
    C = {w: wide(G[w], json.loads((RUNS / f"fu30_wide{s}.json").read_text())) for w, s in W.items()}
    L = ["# FU30: the doubtful window seen wider (6 frames over 12 s), CaptainCook4D dev; truth objective", "",
         f"{len(al)} alerts ({sum(a['true'] for a in al)} true), {mins:.0f} min.", "",
         "| Wording | FU16: true kept, false / 10 min, AUROC | FU30 | better |", "|---|---|---|---|"]
    met = 0
    for w in W:
        r0, r1 = score(al, mins, G[w]), score(al, mins, C[w])
        ok = r1["true"] > r0["true"] and r1["fa10"] <= r0["fa10"] + 1e-9
        met += ok
        L.append(f"| {w} | {r0['true']}, {r0['fa10']:.2f}, {r0['auroc']:.3f} | {r1['true']}, {r1['fa10']:.2f}, {r1['auroc']:.3f} | {'yes' if ok else 'no'} |")
    r0, r1 = score(al, mins, mean_win(G, list(W), al)), score(al, mins, mean_win(C, list(W), al))
    L.append(f"| mean of three | {r0['true']}, {r0['fa10']:.2f}, {r0['auroc']:.3f} (FU19) | {r1['true']}, {r1['fa10']:.2f}, {r1['auroc']:.3f} | |")
    L += ["", f"Rule (EXPERIMENTS.md FU30, fixed before): in ≥ 2 of 3 wordings more true alerts kept at no more false alerts "
          f"per 10 min than FU16: {'met' if met >= 2 else 'not met'} ({met} of 3)."]
    Path("results/fusion/fu30_wide.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def dry():
    Q = questions()
    print(len(Q), "wide looks; spans", min(b - a for _, (a, b) in Q.values()), "…", max(b - a for _, (a, b) in Q.values()), "s")
    for k, (v, w) in list(Q.items())[:2]:
        print(k, w, "|", ask(k.split("|", 1)[1]))


if __name__ == "__main__":
    {"look": look, "dry": dry, "score": main_score}[sys.argv[1]]()
