"""E125: *when*: move the step's onset back with a look before the log's first segment (k2/EXPERIMENTS.md E125). No API; Mac.

K2 v4's *when* (E106) takes the start s of the asked step's first segment in the live fine log (E100c's, trailing 9 s
average, so onsets can lag), else the 9B reader's never-unknown answer on `e100c_fine`. Here, for each question whose log
has the step, the 4B VLM (observer's model, thinking off) looks backwards from s in 3 s windows, [s − 3, s), [s − 6, s − 3),
… down to s − 12 (3 frames at 1 fps, 448 px, as E114): "Do these frames show the person doing this step: "<step>"?
Answer yes or no." The answer is the start of the earliest window in the unbroken run of yes answers ending at s; if the
first window is no, s (as v4). Windows before 0 s are skipped. Within 10 s; paired video bootstrap (10,000, seed 0)
against v4's *when*. Reported, not tested: a fixed 4 s shift (seen before, E114's note). `--stub` scores all-no answers
(must reproduce v4). Writes data/runs/e125_onset_look.json and results/understanding/e125_onset_look.md.
E130: E125_LOG=centred: the same on E100c's three heads decoded with a centred (non-causal) 9 s average (no lag), outputs …_c.
E132: E125_BACK=24: windows back to s − 24 (8, not 4); paired against E125 (outputs …_b24).
E152: E125_SEG=longest: s = the start of the step's longest segment (outputs …_long); paired against E125.
E157 / E157b / E157c: E125_SEG=retrieve [E125_PROMPT=2|3]: s = the start of the step's segment best matching the step text
(outputs …_ret); paired against the same wording's first-segment run.
Usage: [E125_SEG=longest|retrieve] [E125_BACK=24] [E125_PROMPT=2|3] [E125_LOG=centred] uv run python scripts/e125_onset_look.py [--dry | --stub]
"""
import json
import os
import re
import sys
from pathlib import Path

import numpy as np

os.environ["E107_K"] = "3"
sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from e106_v4 import DEV, fine_logs, merged  # noqa: E402
from e107_error_look import frames  # noqa: E402
from k2_bench.understanding import parse_mmss, questions  # noqa: E402

RUNS = Path("data/runs")
REACH = int(os.environ.get("E125_BACK", 12))  # E132: 24 (8 windows back, not 4)
BACK = tuple(range(3, REACH + 1, 3))
PW = os.environ.get("E125_PROMPT", "1")  # E126: "2", E127: "3" = other wordings; own files (suffix _p2, _p3)
CENTRED = os.environ.get("E125_LOG") == "centred"  # E130: the same three heads, centred (non-causal) 9 s average
LONG = os.environ.get("E125_SEG") == "longest"  # E152: s = the start of the step's longest segment, not its first
RETR = os.environ.get("E125_SEG") == "retrieve"  # E157: s = the start of the step's segment best matching the step text
ALT = LONG or RETR
SUF = ("" if PW == "1" else f"_p{PW}") + ("_c" if CENTRED else "") + (f"_b{REACH}" if REACH != 12 else "") + ("_long" if LONG else "") + ("_ret" if RETR else "")
EXP = {"1": "E157", "2": "E157b"}.get(PW, "E157c") if RETR else "E152" if LONG else "E132" if REACH != 12 else "E130" if CENTRED else {"1": "E125", "2": "E126"}.get(PW, "E127")
E125 = RUNS / f"e125_onset_look{'' if PW == '1' else '_p' + PW}.json"  # the same wording's first-segment run (E125 / E126 / E127)
OUT = RUNS / f"e125_onset_look{SUF}.json"


def best_seg(v, step, segs):
    """E157: the segment whose seconds have the highest mean cosine (Qwen3-VL-Embedding frame ↔ step text, as E154)."""
    z = np.load("data/e104_text.npz")
    tx = dict(zip(map(str, z["texts"]), z["e"]))
    f = np.load(f"data/emb1/qwen3vl_emb2b/{v}.npz")
    e = f["e"].astype(np.float32)
    e /= np.linalg.norm(e, axis=1, keepdims=True) + 1e-8
    c, t = e @ tx[step], f["t"]
    return max(segs, key=lambda s: c[(t >= s["t_start"]) & (t < s["t_end"])].mean() if ((t >= s["t_start"]) & (t < s["t_end"])).any() else -1)


def ask(step):
    if PW == "3":  # E127
        return (f"A cooking video, filmed from the cook's eyes: 3 of its frames are attached, in order. Has the step "
                f"\"{step}\" begun in these frames? Answer only yes or no.")
    if PW == "2":
        return (f"Three frames from a first-person cooking video follow, oldest first. Is the person already working on "
                f"\"{step}\" in them? Reply with yes or no only.")
    return (f"These 3 frames, in time order, are from an egocentric cooking video. "
            f"Do these frames show the person doing this step: \"{step}\"? Answer yes or no.")


def main(dry, stub):
    if CENTRED:
        import e100_fine_steps
        e100_fine_steps.CAUSAL = False
    logs, _ = fine_logs()
    qs = [q for q in questions("dev") if q["type"] == "when" and q["video"] in DEV]
    cand = {}
    for q in qs:
        step = re.search(r'"(.+)"', q["question"])[1]
        segs = [s for s in logs[q["video"]] if s["text"] == step]
        if segs:
            s = int((max(segs, key=lambda x: x["t_end"] - x["t_start"]) if LONG else best_seg(q["video"], step, segs) if RETR else segs[0])["t_start"])
            cand[q["qid"]] = (step, s, [(s - b, s - b + 3) for b in BACK if s - b >= 0])
    print(len(qs), "when;", len(cand), "with the step in the log;", sum(len(c[2]) for c in cand.values()), "looks", flush=True)
    if dry:
        print(next(iter(cand.values())))
        return
    old = json.loads(E125.read_text()) if REACH != 12 or ALT else {}
    if stub and REACH != 12:  # E132's stub: E125's answers, then no
        ans = {k: {"windows": c[2], "said": (old[k]["said"] + ["no"])[:len(c[2])]} for k, c in cand.items()}
    else:
        ans = {k: {"windows": c[2], "said": ["no"] * len(c[2])} for k, c in cand.items()} if stub else \
            (json.loads(OUT.read_text()) if OUT.exists() else {k: old[k] for k, c in cand.items() if ALT and k in old and old[k]["windows"] == c[2]})
    if not stub:
        from k2_bench.models import load_model
        m = load_model("qwen35_4b_mlx4", "mps")
        for v in DEV:
            vq = [q for q in qs if q["video"] == v and q["qid"] in cand and q["qid"] not in ans]
            if not vq:
                continue
            fr = frames(v, {w for q in vq for w in cand[q["qid"]][2]})
            for q in vq:
                step, s, ws = cand[q["qid"]]
                said = []
                for w in ws:  # backwards; stop at the first no (later windows cannot extend the run)
                    p = m._template(m.processor, m.config, ask(step), num_images=3, enable_thinking=False)
                    out = m._generate(m.model, m.processor, p, image=fr[w], max_tokens=8, temperature=0.0, verbose=False)
                    said.append(str(getattr(out, "text", out)).split("</think>")[-1].strip())
                    if not said[-1].lower().startswith("yes"):
                        break
                ans[q["qid"]] = {"windows": ws, "said": said}
            OUT.write_text(json.dumps(ans, indent=1))
            print(v, len(vq), "questions looked at", flush=True)
    rd = {v: merged("e100c_fine", v) for v in DEV}
    ok = {"v4": {}, "look": {}, "shift4": {}, "e125": {}}
    moved = 0
    for q in qs:
        a = rd[q["video"]]["answers"].get(q["qid"]) or {}
        tr = parse_mmss(a.get("time")) or parse_mmss(a.get("answer"))
        t4, tl, t_sh = tr, tr, tr
        if q["qid"] in cand:
            step, s, ws = cand[q["qid"]]
            t4, tl, t_sh = s, s, max(0, s - 4)
            for w, said in zip(ws, ans[q["qid"]]["said"]):
                if not said.lower().startswith("yes"):
                    break
                tl = w[0]
            moved += tl != t4
        te = t4
        if old and q["qid"] in old:
            te = old[q["qid"]]["windows"][0][1] if old[q["qid"]]["windows"] else t4  # E125's s (its first segment's start); E152 fix
            for w, said in zip(old[q["qid"]]["windows"], old[q["qid"]]["said"]):
                if not said.lower().startswith("yes"):
                    break
                te = w[0]
        for k, t in (("v4", t4), ("look", tl), ("shift4", t_sh), ("e125", te)):
            ok[k][q["qid"]] = float(t is not None and abs(t - q["t"]) <= 10)
    picks = np.random.default_rng(0).choice(DEV, (10000, len(DEV)), replace=True)

    def boot(a, b):
        per = {v: [(ok[a][q["qid"]], ok[b][q["qid"]]) for q in qs if q["video"] == v] for v in DEV}
        d = np.array([np.mean([x - y for v in p for x, y in per[v]]) for p in picks])
        return np.mean(list(ok[a].values())) - np.mean(list(ok[b].values())), *np.percentile(d, [2.5, 97.5])
    d, lo, hi = boot("look", "v4")
    ds, los, his = boot("shift4", "v4")
    de, loe, hie = boot("look", "e125")
    L = ["# E125 — *when*: move the onset back with a 4B look before the log's first segment" + (" (STUB: all no)" if stub else "")
         + ("" if PW == "1" else f" — {EXP}: wording {PW}") + (" — E130: centred (offline) log" if CENTRED else "")
         + (f" — E132: back to s − {REACH}" if REACH != 12 else "") + (" — E152: from the longest segment" if LONG else "") + (f" — {EXP}: from the segment best matching the step text" if RETR else ""), "",
         f"{len(qs)} *when* questions, {len(DEV)} dev videos; {len(cand)} have the step in the log (looked at); {moved} onsets moved. Objective.", "",
         "| Answer | within 10 s |", "|---|---|",
         f"| onset look ({EXP}) | {np.mean(list(ok['look'].values())):.1%} |",
         f"| first segment ({'centred log' if CENTRED else 'K2 v4, E106'}) | {np.mean(list(ok['v4'].values())):.1%} |",
         f"| fixed 4 s shift (exploratory, chosen after looking; not tested) | {np.mean(list(ok['shift4'].values())):.1%} |", "",
         f"Look − first: {d * 100:+.1f} ({lo * 100:+.1f} … {hi * 100:+.1f}; 95 % interval, videos resampled). "
         f"Shift − first: {ds * 100:+.1f} ({los * 100:+.1f} … {his * 100:+.1f}).", "",
         *([f"E152 − E125 (longest vs first segment, both with the look): {de * 100:+.1f} ({loe * 100:+.1f} … {hie * 100:+.1f}).", ""] if LONG else []),
         *([f"{EXP} − first segment with the look (same wording): {de * 100:+.1f} ({loe * 100:+.1f} … {hie * 100:+.1f}).", ""] if RETR else []),
         *([f"E132 − E125 (reach {REACH} s vs 12 s): {de * 100:+.1f} ({loe * 100:+.1f} … {hie * 100:+.1f}).", ""] if REACH != 12 else []),
         (f"Rule (EXPERIMENTS.md {EXP}, fixed before; E152's): the best-matching segment improves *when* if it − the first segment (both "
          f"with the look) is ≥ +4 points with the interval excluding 0: {'met' if de >= 0.04 and loe > 0 else 'not met'} ({de * 100:+.1f})." if RETR else
          f"Rule (EXPERIMENTS.md E152, fixed before): the longest segment improves *when* if E152 − E125 is ≥ +4 points with the interval "
          f"excluding 0: {'met' if de >= 0.04 and loe > 0 else 'not met'} ({de * 100:+.1f})." if LONG else
          f"Rule (EXPERIMENTS.md E132, fixed before): a longer reach helps if E132 − E125 is ≥ +3 points with the interval excluding 0: "
          f"{'met' if de >= 0.03 and loe > 0 else 'not met'} ({de * 100:+.1f})." if REACH != 12 else
          f"Rule (EXPERIMENTS.md E130, fixed before): the live log's lag accounts for E125's gain if the look's gain on the centred log is "
          f"below +3.2 points (half of E125's +6.3): {'met' if d < 0.032 else 'not met'} ({d * 100:+.1f})." if CENTRED else
          f"Rule (EXPERIMENTS.md {EXP}, fixed before): the look improves *when* if look − first is ≥ +4 points with the interval excluding 0: "
          f"{'met' if d >= 0.04 and lo > 0 else 'not met'}.")]
    Path(f"results/understanding/e125_onset_look{SUF}{'_stub' if stub else ''}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main("--dry" in sys.argv, "--stub" in sys.argv)
