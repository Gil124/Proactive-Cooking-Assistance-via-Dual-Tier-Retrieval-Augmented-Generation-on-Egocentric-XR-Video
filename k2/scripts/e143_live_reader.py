"""E143: a live reader for K2 v4: the log prefilled as it grows, questions answered from the cache (k2/EXPERIMENTS.md
E143). No API; Mac (MLX), the observer's 4B (K2 v4 on one model, E116).

The reader's log is `e100c_fine`'s (the text the 4B read in E105 / E116). Live, a log line can be written once its
segment has closed, so lines are appended in order of their end time (the batch read sorts them by start; the final
text differs in order only). Every 30 s of video, the lines closed in that window are tokenised and fed to the language
model on top of the cache (incremental prefill; no re-reading). At the video's end, each *order* and *presence*
question of the video (the reader's in K2 v4) is answered from a copy of the cache: the question part of the prompt is
prefilled, then greedy decoding (≤ 120 tokens, E143_MAXTOK, thinking off). Timed: each 30 s append, each answer; mlx peak memory.
Also reported: agreement with the batch read's answers (`.Lqwen354bmlx4bits`) and accuracy of both.
Writes data/runs/e143_live_reader.json and results/understanding/e143_live_reader.md.
E145: E143_MODE=once_ids: per question, the batch prompt tokenised whole and fed from an empty cache.
E144: E143_MODE=once_end | once_start: no appends, the whole log fed once in end- / start-time order (is E143's accuracy
loss the line order or the joins?).
E147: E143_DECODE=generate: answers decoded by mlx-vlm's generate from a copy of the live cache (outputs …_gen).
E149: E143_MAXTOK=8000: replies up to the batch read's limit (outputs …_mt8000); E147–E148 lost 17–18 replies cut at 120 tokens.
E146: `all` = the 14 dev videos (live mode), with a paired bootstrap of live − batch accuracy; outputs …_all.
Usage: [E143_MODE=...] uv run python scripts/e143_live_reader.py [--dry] [V ...]   (default: the three longest dev logs)
"""
import json
import os
import re
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, "src")
from k2_bench.understanding import READER, parse_json_list, parse_mmss, questions, score_one  # noqa: E402

RUNS, M = Path("data/runs"), "qwen35_4b_mlx4"
HF = "mlx-community/Qwen3.5-4B-MLX-4bit"
STEP = 30
VIDS = ["16_3", "16_40", "16_17"]
GEN = os.environ.get("E143_DECODE") == "generate"  # E147: answers decoded by mlx-vlm's generate from the live cache
MAXT = int(os.environ.get("E143_MAXTOK", "120"))  # E149: 8000 = the batch read's reply limit
MODE = os.environ.get("E143_MODE", "live")  # E144: once_end / once_start = the whole log fed in one piece (end- / start-time order)
ALL = sys.argv[1:2] == ["all"]
TAGF = f"{'' if MODE == 'live' else '_' + MODE}{'_gen' if GEN else ''}{'' if MAXT == 120 else f'_mt{MAXT}'}{'_all' if ALL else ''}"
OUT = RUNS / f"e143_live_reader{TAGF}.json"


def read_of(v):
    return json.load(open(RUNS / "e100c_fine" / M / f"{v}.understanding.Lqwen354bmlx4bits.json"))


def closes(line):
    m = re.match(r"\[(\d+:\d{2})–(\d+:\d{2})\]", line)
    return parse_mmss(m[2]) if m else 0.0


def main(dry, vids):
    qs = [q for q in questions("dev") if q["video"] in vids and q["type"] in ("order", "presence")]
    plan = {}
    for v in vids:
        lines = sorted(read_of(v)["log"].split("\n"), key=closes)
        end = max(closes(x) for x in lines)
        plan[v] = [(t, [x for x in lines if t - STEP < closes(x) <= t]) for t in range(STEP, int(end) + STEP + 1, STEP)]
        if MODE == "once_end":
            plan[v] = [(int(end), lines)]
        elif MODE in ("once_start", "once_ids"):
            plan[v] = [(int(end), read_of(v)["log"].split("\n"))]
        print(v, len(lines), "lines,", len(plan[v]), "appends,", sum(q["video"] == v for q in qs), "questions", flush=True)
    if dry:
        return
    import mlx.core as mx
    from mlx_vlm import load
    from mlx_vlm.prompt_utils import apply_chat_template
    from mlx_vlm.models.cache import make_prompt_cache
    model, proc = load(HF)
    tok = getattr(proc, "tokenizer", proc)
    lm = model.language_model
    e = getattr(tok, "eos_token_ids", None) or tok.eos_token_id
    eos = set(e) if isinstance(e, (list, set, tuple)) else {e}
    eos |= {i for i in (tok.convert_tokens_to_ids(x) for x in ("<|im_end|>", "<|endoftext|>")) if isinstance(i, int)}

    def feed(cache, ids):
        out = None
        for i in range(0, len(ids), 512):
            out = lm(mx.array([ids[i:i + 512]]), cache=cache)
            mx.eval([c.state for c in cache])
        return out

    def clone(cache):
        sys.path.insert(0, "src")
        from k2_bench.understanding import _clone_cache
        return _clone_cache(cache)
    res = {}
    for v in vids:
        full = apply_chat_template(proc, model.config, READER.format(log="<<LOG>>", questions="<<Q>>"), num_images=0, enable_thinking=False)
        head, rest = full.split("<<LOG>>")
        mid, tail = rest.split("<<Q>>")
        cache = make_prompt_cache(lm)
        t0 = time.perf_counter()
        fed = tok.encode(head, add_special_tokens=False)
        feed(cache, fed)
        text_log = []
        app = [{"t": 0, "lines": 0, "tokens": 0, "s": round(time.perf_counter() - t0, 2)}]
        first = True
        for t, new in plan[v]:
            if not new:
                continue
            ids = tok.encode(("" if first else "\n") + "\n".join(new), add_special_tokens=False)
            first = False
            fed, text_log = fed + ids, text_log + new
            t0 = time.perf_counter()
            feed(cache, ids)
            app.append({"t": t, "lines": len(new), "tokens": len(ids), "s": round(time.perf_counter() - t0, 2)})
        ans = {}
        for q in (q for q in qs if q["video"] == v):
            if MODE == "once_ids":  # E145: the batch prompt's own tokens, from an empty cache
                c = make_prompt_cache(lm)
                t0 = time.perf_counter()
                out = feed(c, tok.encode(apply_chat_template(proc, model.config, READER.format(log=read_of(v)["log"], questions=f"{q['qid']}: {q['question']}"),
                                                             num_images=0, enable_thinking=False), add_special_tokens=False))
            elif GEN:  # E147: mlx-vlm's generate (the batch read's decoding) from a copy of the live cache
                from mlx_vlm import generate
                from mlx_vlm.generate.common import PromptCacheState
                fp = apply_chat_template(proc, model.config, READER.format(log="\n".join(text_log), questions=f"{q['qid']}: {q['question']}"),
                                         num_images=0, enable_thinking=False)
                assert tok.encode(fp, add_special_tokens=False)[:len(fed)] == fed, "live cache's tokens are not the prompt's prefix"
                st = PromptCacheState()
                st.cache, st.token_ids = clone(cache), list(fed)
                t0 = time.perf_counter()
                raw = getattr(g := generate(model, proc, fp, max_tokens=MAXT, temperature=0.0, verbose=False, prompt_cache_state=st), "text", g)
                got = parse_json_list(raw)
                ans[q["qid"]] = {"s": round(time.perf_counter() - t0, 2), "raw": raw, "answer": {**got[0], "qid": q["qid"]} if got else {}}
                continue
            else:
                c = clone(cache)
                t0 = time.perf_counter()
                out = feed(c, tok.encode(mid + f"{q['qid']}: {q['question']}" + tail, add_special_tokens=False))
            y, text = int(mx.argmax(out.logits[0, -1])), []
            for _ in range(MAXT):
                if y in eos:
                    break
                text.append(y)
                out = lm(mx.array([[y]]), cache=c)
                y = int(mx.argmax(out.logits[0, -1]))
            raw = tok.decode(text)
            got = parse_json_list(raw)
            ans[q["qid"]] = {"s": round(time.perf_counter() - t0, 2), "raw": raw, "answer": {**got[0], "qid": q["qid"]} if got else {}}
        res[v] = {"appends": app, "answers": ans}
        OUT.write_text(json.dumps(res, indent=1))
        print(v, "appends max", max(a["s"] for a in app[1:]), "s; answers median", np.median([a["s"] for a in ans.values()]), "s", flush=True)
    peak = mx.get_peak_memory() / 2 ** 30
    aps = [a["s"] for v in res for a in res[v]["appends"][1:]]
    anss = [a["s"] for v in res for a in res[v]["answers"].values()]
    agree, ok_l, ok_b = [], [], []
    for q in qs:
        b = read_of(q["video"])["answers"].get(q["qid"]) or {}
        lv = res[q["video"]]["answers"][q["qid"]]["answer"]
        agree.append(str(lv.get("choice", "")).strip().lower()[:1] == str(b.get("choice", "")).strip().lower()[:1])
        ok_l.append(score_one(q, lv, None) or 0)
        ok_b.append(score_one(q, b, None) or 0)
    p90, med = np.percentile(aps, 90), np.median(anss)
    vs = sorted({q["video"] for q in qs})  # E146: paired video bootstrap of live − batch accuracy
    per = {v: [(ok_l[i], ok_b[i]) for i, q in enumerate(qs) if q["video"] == v] for v in vs}
    picks = np.random.default_rng(0).choice(vs, (10000, len(vs)), replace=True)
    dd = np.array([np.mean([a - b for v in p for a, b in per[v]]) for p in picks])
    dlo, dhi = np.percentile(dd, [2.5, 97.5])
    L = ["# E143 — a live reader for K2 v4: the log prefilled as it grows, questions answered from the cache (4B, MLX)"
         + (" — E147: answers by mlx-vlm's generate" if GEN else "") + (f" — E149: replies up to {MAXT} tokens" if MAXT != 120 else "") + ("" if MODE == "live" else (f" — E145: the batch prompt's own tokens" if MODE == "once_ids" else f" — E144 arm {MODE}: the whole log in one piece, {'end' if MODE == 'once_end' else 'start'}-time order")), "",
         f"Videos {', '.join(vids)} (the longest dev logs); lines appended every {STEP} s once their segment closes; "
         f"{len(qs)} order / presence questions answered at the end. One process, one model.", "",
         "| Measure | value |", "|---|---|",
         f"| 30 s appends | {len(aps)} |", f"| append time median / 90th pct / max | {np.median(aps):.2f} / {p90:.2f} / {max(aps):.2f} s |",
         f"| head prefill (instructions, once) | {np.mean([res[v]['appends'][0]['s'] for v in res]):.2f} s |",
         f"| answer time median / 90th pct / max | {med:.1f} / {np.percentile(anss, 90):.1f} / {max(anss):.1f} s |",
         f"| mlx peak memory | {peak:.1f} GB |",
         f"| agreement with the batch read (choice) | {np.mean(agree):.0%} |",
         f"| accuracy: live / batch read | {np.mean(ok_l):.1%} / {np.mean(ok_b):.1%} |",
         f"| live − batch (95 % interval, videos resampled) | {(np.mean(ok_l) - np.mean(ok_b)) * 100:+.1f} ({dlo * 100:+.1f} … {dhi * 100:+.1f}) |", "",
         f"Rule (EXPERIMENTS.md E143, fixed before): the live reader keeps up and answers in time if the 90th percentile of the 30 s "
         f"appends is ≤ 30 s and the median answer is ≤ 10 s: {'met' if p90 <= 30 and med <= 10 else 'not met'}. "
         "(Agreement and accuracy are reported, not part of the rule: the line order and tokenisation at the joins differ from the batch read.)"]
    if len(vids) == 14:
        L += ["", f"Rule (EXPERIMENTS.md {('E149' if MAXT != 120 else 'E148' if MODE == 'once_start' else 'E147') if GEN else 'E146'}, fixed before): the live reader answers as well as the batch read if the interval of live − batch "
              f"lies within ±3 points: {'met' if dlo > -0.03 and dhi < 0.03 else 'not met'}; it is no worse if the interval's upper end is > 0: "
              f"{'yes' if dhi > 0 else 'no'}."]
    Path(f"results/understanding/e143_live_reader{TAGF}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if a == ["all"]:  # E146
        sys.path.insert(0, "scripts")
        a = json.loads((RUNS / "e93_live" / "meta.json").read_text())["videos"]
    main("--dry" in sys.argv, a or VIDS)
