"""E107: are the annotated errors visible to the local VLM at all? (k2/EXPERIMENTS.md E107). No API; Mac (MLX).

For each dev *error* question (14 dev videos; each annotated error, gold yes, is paired with another video's error of the
same category, gold no, over the same step window), the observer's VLM (Qwen3.5 4B MLX, `qwen35_4b_mlx4`) sees K = 6
frames evenly spaced over the question's own window (its stated start–end; 1 fps grid; resized to 448 px wide), in time
order, with the question asked of the frames instead of the record. No memory, no notes: an upper reference for what a
look at the right moment can tell. Greedy, one call per question. Scored as the benchmark (`score_one`; balanced
accuracy, chance 50 %); paired video bootstrap (10,000 resamples, seed 0), against chance and against the 9B reader on
`e100c_fine`. Writes data/runs/e107_error_look.json and results/understanding/e107_error_look.md.
E107_ARM (later arms; only that one thing changes):
  look (E107, default): as above.
  text (E107b): no frames; the same question asked of the description alone ("did this happen", no frames sentence).
  ref  (E113): as log, plus 3 reference frames first: the same step in another dev video of the recipe with no
                annotated error in that step (its annotated segment; the first such video by id); prompt says which is which.
  E107_K=12 (E111): 12 frames instead of 6 (outputs …_k12).
  E107_TOK=64 (E109b): longer replies; the first yes / no word is the answer (outputs …_t64).
  E107_VLM=<hf id> (E109): that MLX VLM instead of the 4B, with any arm (outputs …_9b).
  log  (E108):  frames from the live fine step log instead of the stated window: 6 frames evenly spaced over the first
                segment of the asked step in the log (as *when* by rule; E100c's log); the stated window is removed
                from the question; if the log lacks the step, the 9B reader's answer on `e100c_fine`.
Writes data/runs/e107_error_look.json and results/understanding/e107_error_look.md (look); …_{arm} for the others.
Usage: uv run python scripts/e107_error_look.py [--dry]   (--dry: frames and prompts only, no model)
"""
import os
import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")
from k2_bench.datasets import captaincook4d  # noqa: E402
from k2_bench.understanding import parse_mmss, questions, score_one  # noqa: E402
from k2_bench.video import sample_frames  # noqa: E402

K, WIDTH = int(os.environ.get("E107_K", 6)), 448  # E111: E107_K=12
RUNS = Path("data/runs")
ARM = os.environ.get("E107_ARM", "look")
PW = os.environ.get("E107_PROMPT", "1")  # E119 / E120: "2", E121: "3" (paraphrased prompts)
P2 = PW != "1"
REFN = int(os.environ.get("E107_REFN", 0))  # E117: 1 = the second eligible reference video (the first if only one)
TOK = int(os.environ.get("E107_TOK", 16))  # E109b: E107_TOK=64; the first yes / no word of the reply is the answer
VLM = os.environ.get("E107_VLM")  # E109: another MLX VLM (hf id) in place of the observer's 4B
SUF = ("" if ARM == "look" else f"_{ARM}") + ("_9b" if VLM else "") + (f"_k{K}" if K != 6 else "") + (f"_t{TOK}" if TOK != 16 else "") + (f"{REFN + 1}" if REFN else "") + (f"_p{PW}" if P2 else "")
OUT = RUNS / f"e107_error_look{SUF}.json"
TAG = ("E120" if ARM == "look" else "E121" if PW == "3" else "E119") if P2 else ("E117" if REFN else "E113") if ARM == "ref" else "E109b" if TOK != 16 else "E111" if K != 6 else "E109" if VLM else {"look": "E107", "text": "E107b", "log": "E108"}[ARM]


def step_of(q):
    return re.search(r'During "(.+?)" \(around', q["question"])[1]


def log_windows():
    os.environ.update(E100_ENCS="siglip2_so400m,dinov2_l14,qwen3vl_emb2b", E100_CAUSAL="1", E100_TAG="e100c",
                      E100_SRC="e93_live", E100_OUT="e100c_fine")
    from e100_fine_steps import fine_logs
    logs, _ = fine_logs()
    out = {}
    for v, segs in logs.items():
        for st in {s["text"] for s in segs}:
            mine = [s for s in segs if s["text"] == st]
            out[v, st] = (int(mine[0]["t_start"]), int(np.ceil(mine[0]["t_end"])))
    return out


def references():
    """E113: (video, step) → (other video, its annotated segment of the step) with no annotated error in that step."""
    from e100_fine_steps import DEV, GOLD
    from k2_bench.understanding import _errors, clean
    errs, out = _errors(), {}
    for v in DEV:
        for st in {clean(g["source_label"]) for g in GOLD[v]}:
            for o in DEV:
                if o == v or o.split("_")[0] != v.split("_")[0] or any(clean(e["step"]) == st for e in errs.get(o, [])):
                    continue
                g = [g for g in GOLD[o] if clean(g["source_label"]) == st]
                if g:
                    out.setdefault((v, st), []).append((o, (int(g[0]["t_start"]), int(g[0]["t_end"]))))
    out = {k: c[min(REFN, len(c) - 1)] for k, c in out.items()}
    return out


def window(q, lw=None):
    if ARM in ("log", "ref"):
        return lw.get((q["video"], step_of(q)))
    a, b = re.search(r"\(around (\d+:\d{2})–(\d+:\d{2})\)", q["question"]).groups()
    return parse_mmss(a), parse_mmss(b)


def frames(v, wins):
    want = {w: list(np.linspace(w[0], max(w[0], w[1] - 1), K).round()) for w in wins}
    need = sorted({t for ts in want.values() for t in ts})
    got, k = {}, 0
    for t, f in sample_frames(captaincook4d.video_path(v), 1.0, max(need) + 2.0):
        while k < len(need) and t >= need[k] - 0.5:
            im = Image.fromarray(f)
            got[need[k]] = im.resize((WIDTH, round(im.height * WIDTH / im.width)))
            k += 1
        if k == len(need):
            break
    return {w: [got[t] for t in ts if t in got] for w, ts in want.items()}


def prompt(q, k):
    if ARM == "text":
        return "From the description alone: " + q["question"].replace("does the record show this", "did this happen")
    if ARM == "ref" and k > K:
        q = {**q, "question": re.sub(r" \(around [^)]*\)", "", q["question"])}
        return ("The first 3 frames show this step done correctly by another person, as a reference. The next "
                f"{k - 3} frames, in time order, are from the egocentric cooking video in question. "
                + q["question"].replace("does the record show this", f"do the last {k - 3} frames show this"))
    if P2:
        step = re.search(r'During "(.+?)"', q["question"])[1]
        desc = re.search(r'show this: "(.+)"\?', q["question"])[1]
        if PW == "3":
            return (f"A question about a cooking video; {k} of its frames are attached, in order. While the person was doing "
                    f"\"{step}\", did this happen: \"{desc}\"? Answer only yes or no.")
        return (f"Look at these {k} frames from a first-person cooking video, in time order. The step being done is "
                f"\"{step}\". Is this visible in them: \"{desc}\"? Reply yes or no.")
    if ARM in ("log", "ref"):
        q = {**q, "question": re.sub(r" \(around [^)]*\)", "", q["question"])}
    return (f"These {k} frames, in time order, are from an egocentric cooking video. "
            + q["question"].replace("does the record show this", "do these frames show this"))


def bal(qs, ok, pick):
    s = {"yes": [], "no": []}
    for v in pick:
        for q in qs:
            if q["video"] == v:
                s[q["gold"]].append(ok[q["qid"]])
    return (np.mean(s["yes"]) + np.mean(s["no"])) / 2 if s["yes"] and s["no"] else 0.5


def main(dry):
    from e93_compare import merged
    vids = sorted(json.loads((RUNS / "e93_live" / "meta.json").read_text())["videos"])
    qs = [q for q in questions("dev") if q["type"] == "error" and q["video"] in vids]
    lw = log_windows() if ARM in ("log", "ref") else None
    refs = references() if ARM == "ref" else {}
    print(TAG, len(qs), "error questions,", len({window(q, lw) for q in qs} - {None}), "windows", flush=True)
    if dry:
        v = qs[0]["video"]
        fr = frames(v, {window(q, lw) for q in qs if q["video"] == v} - {None})
        for q in qs[:2]:
            w = window(q, lw)
            print(w, w and len(fr[w]), refs.get((v, step_of(q))), "|", prompt(q, K + 3 * bool(refs.get((v, step_of(q))))))
        if ARM == "ref":
            print(sum(bool(refs.get((q["video"], step_of(q)))) for q in qs if window(q, lw)), "of", sum(bool(window(q, lw)) for q in qs), "looks have a reference")
        return
    from k2_bench.models import load_model
    if VLM:
        from types import SimpleNamespace
        from mlx_vlm import generate, load
        from mlx_vlm.prompt_utils import apply_chat_template
        model, proc = load(VLM)
        m = SimpleNamespace(model=model, processor=proc, config=model.config, _template=apply_chat_template, _generate=generate)
    else:
        m = load_model("qwen35_4b_mlx4", "mps")
    ans = json.loads(OUT.read_text()) if OUT.exists() else {}
    for v in vids:
        vq = [q for q in qs if q["video"] == v and q["qid"] not in ans]
        if not vq:
            continue
        fr = frames(v, {window(q, lw) for q in vq} - {None}) if ARM != "text" else {}
        rf = {}
        for q in vq:
            ref = refs.get((v, step_of(q)))
            if ref and window(q, lw) and ref not in rf:
                w = ref[1]
                rf[ref] = [im for im in frames(ref[0], {w})[w]][1::2][:3]  # 3 of 6 evenly spaced
        for q in vq:
            w = window(q, lw)
            if ARM in ("log", "ref") and w is None:
                ans[q["qid"]] = {"answer": None, "fallback": True}
                continue
            ims = fr.get(w, [])
            if ARM == "ref":
                ref = refs.get((v, step_of(q)))
                ims = (rf[ref] if ref else []) + ims
                if not ref:  # no reference video: as E108
                    ims = fr.get(w, [])
            p = m._template(m.processor, m.config, prompt(q, len(ims)), num_images=len(ims), enable_thinking=False)
            out = m._generate(m.model, m.processor, p, image=ims, max_tokens=TOK, temperature=0.0, verbose=False)
            raw = str(getattr(out, "text", out)).split("</think>")[-1].strip()
            yn = re.search(r"\b(yes|no)\b", raw, re.I) if TOK != 16 else None
            ans[q["qid"]] = {"answer": yn[1] if yn else raw, "raw": raw}
        OUT.write_text(json.dumps(ans, indent=1))
        print(v, len(vq), "answered", flush=True)
    rd = {v: merged("e100c_fine", v) for v in vids}
    read = {q["qid"]: score_one(q, rd[q["video"]]["answers"].get(q["qid"]), None) for q in qs}
    look = {q["qid"]: read[q["qid"]] if ans[q["qid"]].get("fallback") else score_one(q, ans[q["qid"]], None) for q in qs}
    fell = sum(bool(ans[q["qid"]].get("fallback")) for q in qs)
    picks = np.random.default_rng(0).choice(vids, (10000, len(vids)), replace=True)
    dc = np.array([bal(qs, look, p) - 0.5 for p in picks])
    dr = np.array([bal(qs, look, p) - bal(qs, read, p) for p in picks])
    b_l, b_r = bal(qs, look, vids), bal(qs, read, vids)
    (cl, ch), (rl, rh) = np.percentile(dc, [2.5, 97.5]), np.percentile(dr, [2.5, 97.5])
    yes = np.mean([str(ans[q["qid"]]["answer"]).lower().startswith("yes") for q in qs if not ans[q["qid"]].get("fallback")])
    ref = {}
    if (ARM != "look" or P2) and (RUNS / "e107_error_look.json").exists():  # paired with E107's answers
        e = json.loads((RUNS / "e107_error_look.json").read_text())
        ref = {q["qid"]: score_one(q, e[q["qid"]], None) for q in qs}
    tags = sorted({q["tag"] for q in qs})
    title = {"look": "the annotated errors, looked at directly: 4B VLM on 6 frames of the question's window",
             "text": "text-only control: the 4B asked the same error questions with no frames",
             "log": "errors looked at where the live fine step log puts the step (no annotated window)",
             "ref": "errors looked at over the live log's segment, with 3 reference frames of the step done correctly"}[ARM] + (" — paraphrased prompt" if P2 else "")
    L = [f"# {TAG} — {title}", "",
         f"{len(qs)} *error* questions, {len(vids)} dev videos (gold yes = the video's annotated error, no = another video's error of the same "
         f"category, same window). Objective. The VLM answered yes to {yes:.0%}" + (f"; the log lacked the step for {fell} (the reader's answer)" if ARM == "log" else "") + ".", "",
         "| Answers | balanced accuracy |", "|---|---|", f"| {'9B' if VLM else '4B'} VLM, {TAG} | {b_l:.1%} |",
         f"| 9B reader on `e100c_fine` (memory) | {b_r:.1%} |", "", "| Tag | n | VLM accuracy |", "|---|---|---|"]
    L += [f"| {t} | {sum(q['tag'] == t for q in qs)} | {np.mean([look[q['qid']] for q in qs if q['tag'] == t]):.1%} |" for t in tags]
    L += ["", f"VLM − chance: {(b_l - 0.5) * 100:+.1f} ({cl * 100:+.1f} … {ch * 100:+.1f}); VLM − reader: {(b_l - b_r) * 100:+.1f} "
          f"({rl * 100:+.1f} … {rh * 100:+.1f}); 95 % intervals, videos resampled."]
    if VLM or K != 6 or ARM == "ref" or (P2 and ARM != "look"):  # E109 / E111 / E113: paired with E108 (the 4B on the same windows)
        e8 = json.loads((RUNS / "e107_error_look_log.json").read_text())
        four = {q["qid"]: read[q["qid"]] if e8[q["qid"]].get("fallback") else score_one(q, e8[q["qid"]], None) for q in qs}
        dn = np.array([bal(qs, look, p) - bal(qs, four, p) for p in picks])
        b_9, b_l4, (nl, nh) = b_l, bal(qs, four, vids), np.percentile(dn, [2.5, 97.5])
        L += [f"{TAG} − E108 (4B, 6 frames), same windows: {(b_9 - b_l4) * 100:+.1f} ({nl * 100:+.1f} … {nh * 100:+.1f}); E108 {b_l4:.1%}."]
    if ref:
        de = np.array([bal(qs, ref, p) - bal(qs, look, p) for p in picks])
        b_e, (el, eh) = bal(qs, ref, vids), np.percentile(de, [2.5, 97.5])
        L += [f"E107 (frames of the stated window) − {TAG}: {(b_e - b_l) * 100:+.1f} ({el * 100:+.1f} … {eh * 100:+.1f}); E107 {b_e:.1%}."]
    if ARM == "look" and not P2:
        L += ["", f"Rule (EXPERIMENTS.md E107, fixed before): the errors are visible to the local VLM if its balanced accuracy − 50 % is ≥ +5 points "
              f"with the interval excluding 0: {'met' if b_l - 0.5 >= 0.05 and cl > 0 else 'not met'}."]
    elif P2 and ARM == "look":
        L += ["", f"Rule (EXPERIMENTS.md E120, fixed before): the errors stay visible under another wording if E120's balanced accuracy − 50 % "
              f"is ≥ +5 points with the interval excluding 0: {'met' if b_l - 0.5 >= 0.05 and cl > 0 else 'not met'} ({(b_l - 0.5) * 100:+.1f}, "
              f"{cl * 100:+.1f} … {ch * 100:+.1f})."]
    elif P2:
        L += ["", f"Rule (EXPERIMENTS.md {TAG}, fixed before): the error look holds under another wording if {TAG} − reader is ≥ +5 points with "
              f"the interval excluding 0: {'met' if b_l - b_r >= 0.05 and rl > 0 else 'not met'} ({(b_l - b_r) * 100:+.1f}, {rl * 100:+.1f} … {rh * 100:+.1f})."]
    elif ARM == "ref":
        L += ["", f"Rule (EXPERIMENTS.md {TAG}, fixed before): a reference of the step done correctly helps if {TAG} − E108 is ≥ +5 points "
              f"with the interval excluding 0: {'met' if b_9 - b_l4 >= 0.05 and nl > 0 else 'not met'} ({(b_9 - b_l4) * 100:+.1f}, {nl * 100:+.1f} … {nh * 100:+.1f})."]
    elif TOK != 16:
        L += ["", f"Rule (EXPERIMENTS.md E109b, fixed before): the 9B looks better than the 4B if E109b − E108 is ≥ +5 points with the "
              f"interval excluding 0: {'met' if b_9 - b_l4 >= 0.05 and nl > 0 else 'not met'} ({(b_9 - b_l4) * 100:+.1f}, {nl * 100:+.1f} … {nh * 100:+.1f})."]
    elif K != 6:
        L += ["", f"Rule (EXPERIMENTS.md E111, fixed before): more frames help if E111 − E108 is ≥ +5 points with the interval excluding 0: "
              f"{'met' if b_9 - b_l4 >= 0.05 and nl > 0 else 'not met'} ({(b_9 - b_l4) * 100:+.1f}, {nl * 100:+.1f} … {nh * 100:+.1f})."]
    elif VLM:
        L += ["", f"Rule (EXPERIMENTS.md E109, fixed before): the 9B looks better than the 4B if E109 − E108 is ≥ +5 points with the "
              f"interval excluding 0: {'met' if b_9 - b_l4 >= 0.05 and nl > 0 else 'not met'} ({(b_9 - b_l4) * 100:+.1f}, {nl * 100:+.1f} … {nh * 100:+.1f})."]
    elif ARM == "text":
        L += ["", f"Rule (EXPERIMENTS.md E107b, fixed before): E107's score comes from the frames if E107 − text-only is ≥ +5 points with the "
              f"interval excluding 0: {'met' if b_e - b_l >= 0.05 and el > 0 else 'not met'}."]
    else:
        L += ["", f"Rule (EXPERIMENTS.md E108, fixed before): the live log's windows let the VLM answer errors if {TAG} − reader is ≥ +5 points "
              f"with the interval excluding 0: {'met' if b_l - b_r >= 0.05 and rl > 0 else 'not met'}."]
    Path(f"results/understanding/e107_error_look{SUF}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main("--dry" in sys.argv)
