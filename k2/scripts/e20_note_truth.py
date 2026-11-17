"""E20: are K2's notes true to the video, whatever the recipe says? (EXPERIMENTS.md E20)

The understanding score grades K2 against recipe-step gold only, so a true note about something
that is not a step (opening the fridge, rinsing a tomato) counts as wrong, and time between
steps is never asked about. Here each sampled memory segment of dev06b's Qwen3.5 4B run is shown
to a vision judge as 3 frames from its span with K2's note; the judge, which never sees the
recipe or the gold, says what is happening, whether the note is correct, and whether the activity
is recipe work or other kitchen activity.

Sample: the ACTION segment under every `now` question (to see how many red cells are true
notes), plus 8 other ACTION segments per video (seed 0), so time between steps is covered.
Writes data/e20/judgments.jsonl (cache), results/e20/frames/*.jpg, results/e20_note_truth.md and
results/e20/review.html (the author checks the judge; open through scripts/serve_review.py).
Usage: uv run python scripts/e20_note_truth.py [--judge google/gemini-3.8-flash] [--workers 8]
"""
import argparse
import base64
import html
import io
import json
import os
import random
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2
import requests
from dotenv import load_dotenv
from PIL import Image

sys.path.insert(0, "src")
from k2_bench import segments  # noqa: E402
from k2_bench.understanding import mmss, questions  # noqa: E402

load_dotenv(".env")
load_dotenv("../k1/.env")
ap = argparse.ArgumentParser()
ap.add_argument("--judge", default="google/gemini-3.8-flash")
ap.add_argument("--workers", type=int, default=8)
ap.add_argument("--per-video", type=int, default=8)
ap.add_argument("--run", default="dev06b")
ap.add_argument("--model", default="qwen35_4b_mlx4")
ap.add_argument("--standard", choices=["strict", "author"], default="strict",
                help="author: is what the note says true of the frames (author's standard, E20b)")
ap.add_argument("--only-author-keys", action="store_true",
                help="judge only the segments the author labelled (validation)")
ap.add_argument("--per-claim", action="store_true",
                help="E36b: judge each claim of a joined entry (' / then: ') on its own")
args = ap.parse_args()

RUN, MID = Path(f"data/runs/{args.run}"), args.model
TAG = "" if (args.run, MID, args.standard) == ("dev06b", "qwen35_4b_mlx4", "strict") \
    else f"_{args.run}_{MID}_{args.standard}"
LOCAL = args.judge.split(":", 1)[1] if args.judge.startswith("local:") else None
if LOCAL:  # E31: local vision judge (mlx-vlm), cached apart from the API judge's
    TAG += "_L" + re.sub(r"[^a-z0-9]+", "", LOCAL.split("/")[-1].lower())[:16]
    args.workers = 1
if args.per_claim:
    TAG += "_claims"
CACHE, OUT = Path(f"data/e20/judgments{TAG}.jsonl"), Path("results/e20")
(OUT / "frames").mkdir(parents=True, exist_ok=True)
CACHE.parent.mkdir(parents=True, exist_ok=True)
videos = json.loads((RUN / "meta.json").read_text())["videos"]
gold = segments.load()

PROMPT = """These are 3 frames, in time order, from a first-person video of a person in a kitchen, \
covering {a}-{b}. An automatic note describes this span:
  Food: {food}
  Action: {action}

1. In at most 15 words: what is the person actually doing in this span, and with what?
2. Is the Action note correct for this span? "correct": its main claim matches what happens; \
"partly": right action or right object but not both, or true for only part of the span; \
"wrong": it does not match.
3. Is the Food note correct? Same scale ("none visible" is correct only if no food is visible).
4. Kind of activity: "recipe" (working on the food: cutting, mixing, measuring, adding, \
cooking, plating), "kitchen" (other kitchen activity: fetching or putting away items, opening \
the fridge, washing hands or tools, cleaning, reading, waiting), or "unclear".
Answer with JSON only: {{"what": "...", "action": "correct|partly|wrong", \
"food": "correct|partly|wrong", "activity": "recipe|kitchen|unclear"}}"""
if args.standard == "author":  # E20b: the author's standard (AUTHOR_REVIEW.md §3)
    PROMPT = PROMPT.replace(
        """2. Is the Action note correct for this span? "correct": its main claim matches what happens; \
"partly": right action or right object but not both, or true for only part of the span; \
"wrong": it does not match.""",
        """2. Is what the Action note says true of these frames? Judge only what it claims, not what \
it leaves out, and it may be true of just some of the frames. "correct": what it says is true; \
"partly": partly true (right action but wrong or vague object, or the reverse); "wrong": false.""")
    PROMPT = PROMPT.replace("3. Is the Food note correct? Same scale",
                            "3. Is what the Food note says true? Same scale")


def segs_of(vid):
    tr = json.loads((RUN / MID / f"{vid}.memory.json").read_text())["tracks"]
    return tr.get("action", []), tr.get("food", [])


def text_at(track, t):
    return next((s.get("text", "") for s in track if s["t_start"] <= t < s["t_end"]), "")


def gold_at(vid, t):
    return next((g["source_label"] for g in gold.get(vid, [])
                 if g["entity_id"] == "action" and g["t_start"] <= t < g["t_end"]), None)


# ---------------------------------------------------------------- sample
now_score = {}
for vid in videos:
    f = RUN / MID / f"{vid}.understanding.json"
    if f.exists():
        j = json.loads(f.read_text())["judged"]
        now_score.update({k: v.get("score", 0) for k, v in j.items() if "/now/" in k})
items, rng = {}, random.Random(0)
for vid in videos:
    act, food = segs_of(vid)
    for q in [q for q in questions("dev") if q["video"] == vid and q["type"] == "now"]:
        s = next((s for s in act if s["t_start"] <= q["t"] < s["t_end"]), None)
        if s:
            key = f"{vid}@{s['t_start']:.1f}"
            items.setdefault(key, {"vid": vid, "seg": s, "now": []})["now"].append(
                {"qid": q["qid"], "gold": q["gold"], "score": now_score.get(q["qid"])})
    rest = [s for s in act if f"{vid}@{s['t_start']:.1f}" not in items and s["t_end"] - s["t_start"] >= 2]
    for s in rng.sample(rest, min(args.per_video, len(rest))):
        items[f"{vid}@{s['t_start']:.1f}"] = {"vid": vid, "seg": s, "now": []}
if args.only_author_keys:
    keep = set(json.load(open("results/e20/author_labels.json")))
    items = {k: v for k, v in items.items() if k in keep}
for key, it in items.items():
    s, (_, food) = it["seg"], segs_of(it["vid"])
    a, b = s["t_start"], s["t_end"]
    it.update(key=key, a=a, b=b, action=s.get("text", ""), food=text_at(food, (a + b) / 2),
              gold=gold_at(it["vid"], (a + b) / 2),
              ts=[a + (b - a) * x for x in (0.15, 0.5, 0.85)])
if args.per_claim:  # E36b: claim i pairs action claim i with food claim i (or the last one)
    SEP, split = " / then: ", {}
    for key, it in items.items():
        ac, fc = it["action"].split(SEP), it["food"].split(SEP)
        for i in range(max(len(ac), len(fc))):
            split[f"{key}#{i}"] = {**it, "key": f"{key}#{i}", "claim": i,
                                   "new": [f for f, c in (("action", ac), ("food", fc)) if i < len(c)],
                                   "action": ac[min(i, len(ac) - 1)], "food": fc[min(i, len(fc) - 1)]}
    items = split


# ---------------------------------------------------------------- frames
def frames(it):
    strip = OUT / "frames" / f"{it['key'].split('#')[0].replace('@', '_')}.jpg"
    cap = cv2.VideoCapture(f"data/review_video/{it['vid']}.mp4")
    imgs = []
    for t in it["ts"]:
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
        ok, fr = cap.read()
        if ok:
            imgs.append(Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)))
    cap.release()
    if not strip.exists() and imgs:
        w, h = imgs[0].size
        canvas = Image.new("RGB", (w * len(imgs), h))
        for i, im in enumerate(imgs):
            canvas.paste(im, (i * w, 0))
        canvas.save(strip, quality=80)
    return imgs


def b64(im):
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=85)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


# ---------------------------------------------------------------- judge
_MLX = {}


def judge_local(imgs, text):
    if not _MLX:
        from mlx_vlm import generate, load
        from mlx_vlm.prompt_utils import apply_chat_template
        model, proc = load(LOCAL)
        _MLX.update(model=model, proc=proc, generate=generate, template=apply_chat_template)
    p = _MLX["template"](_MLX["proc"], _MLX["model"].config, text, num_images=len(imgs),
                         enable_thinking=False)
    out = _MLX["generate"](_MLX["model"], _MLX["proc"], p, image=imgs, max_tokens=400,
                           temperature=0.0, verbose=False)
    raw = getattr(out, "text", out).split("</think>")[-1]
    m = re.search(r"\{.*\}", raw, re.S)
    try:
        return {**json.loads(m[0]), "raw": raw} if m else {"raw": raw}
    except json.JSONDecodeError:
        return {"raw": raw}


def judge(it):
    imgs = frames(it)
    text = PROMPT.format(a=mmss(it["a"]), b=mmss(it["b"]), food=it["food"] or "(none)",
                         action=it["action"] or "(none)")
    if LOCAL:
        return judge_local([im.resize((im.width // 2, im.height // 2)) for im in imgs], text)
    body = {"model": args.judge, "temperature": 0, "max_tokens": 1024,
            "reasoning": {"effort": "low"},
            "messages": [{"role": "user", "content": [
                *({"type": "image_url", "image_url": {"url": b64(im)}} for im in imgs),
                {"type": "text", "text": text}]}]}
    for attempt in range(8):
        try:
            r = requests.post("https://openrouter.ai/api/v1/chat/completions", json=body,
                              headers={"Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}"},
                              timeout=120)
        except requests.RequestException:
            time.sleep(min(60, 2 ** attempt))
            continue
        if r.status_code in (429, 500, 502, 503, 504):
            time.sleep(min(60, 2 ** attempt))
            continue
        r.raise_for_status()
        raw = r.json()["choices"][0]["message"].get("content") or ""
        m = re.search(r"\{.*\}", raw, re.S)
        try:
            return {**json.loads(m[0]), "raw": raw} if m else {"raw": raw}
        except json.JSONDecodeError:
            return {"raw": raw}
    return {"raw": "failed"}


done = {}
if CACHE.exists():
    for line in open(CACHE):
        d = json.loads(line)
        done[d["key"]] = d
todo = [it for k, it in items.items() if k not in done]
print(f"{len(items)} segments, {len(todo)} to judge", flush=True)
with ThreadPoolExecutor(args.workers) as pool, open(CACHE, "a") as f:
    for it, j in zip(todo, pool.map(judge, todo)):
        rec = {k: it[k] for k in ("key", "vid", "a", "b", "action", "food", "gold", "now",
                                  "claim", "new") if k in it}
        rec["judge"] = j
        f.write(json.dumps(rec) + "\n")
        f.flush()
        done[it["key"]] = rec
recs = [done[k] for k in items if k in done]

# ---------------------------------------------------------------- report
if args.per_claim:  # E36b report: claim-level precision, first vs later claims
    def cshare(rs, f, val):
        rs = [r for r in rs if f in r["new"] and r["judge"].get(f)]
        return (f"{sum(r['judge'][f] == val for r in rs) / len(rs):.0%} ({len(rs)})" if rs else "-")
    segs = {}
    for r in recs:
        segs.setdefault(r["key"].split("#")[0], []).append(r)
    def allok(f):
        ok = [all(r["judge"].get(f) in ("correct", "partly") for r in rs if f in r["new"])
              for rs in segs.values() if len([r for r in rs if f in r["new"]]) > 1]
        return f"{sum(ok) / len(ok):.0%} of {len(ok)}" if ok else "-"
    first, later = [r for r in recs if r["claim"] == 0], [r for r in recs if r["claim"] > 0]
    lines = [f"# E36b — each claim judged on its own ({RUN.name}, {MID}, {args.standard})", "",
             f"Judge `{args.judge}`, the segment's 3 frames, one claim at a time (n = claims).", "",
             "| Claims | Action correct | Action wrong | Food correct | Food wrong |", "|---|---|---|---|---|"]
    for name, rs in (("First claim", first), ("Later claims", later), ("All claims", recs)):
        lines.append(f"| {name} | {cshare(rs, 'action', 'correct')} | {cshare(rs, 'action', 'wrong')} | "
                     f"{cshare(rs, 'food', 'correct')} | {cshare(rs, 'food', 'wrong')} |")
    lines += ["", f"Entries with more than one claim where every claim is correct or partly: action "
              f"{allok('action')}, food {allok('food')}.", ""]
    Path(f"results/e20_note_truth{TAG}.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    sys.exit(0)
def share(rs, field, val):
    rs = [r for r in rs if r["judge"].get(field)]
    return f"{sum(r['judge'][field] == val for r in rs) / len(rs):.0%}" if rs else "-"


def row(name, rs):
    return (f"| {name} | {len(rs)} | {share(rs, 'action', 'correct')} | "
            f"{share(rs, 'action', 'partly')} | {share(rs, 'action', 'wrong')} | "
            f"{share(rs, 'food', 'correct')} | {share(rs, 'activity', 'kitchen')} |")


during = [r for r in recs if r["gold"]]
between = [r for r in recs if not r["gold"]]
kitchen = [r for r in recs if r["judge"].get("activity") == "kitchen"]
recipe = [r for r in recs if r["judge"].get("activity") == "recipe"]
nows = [(n, r) for r in recs for n in r["now"] if n["score"] is not None]
red = [(n, r) for n, r in nows if n["score"] == 0]
red_true = [(n, r) for n, r in red if r["judge"].get("action") == "correct"]
red_true_kitchen = [(n, r) for n, r in red_true if r["judge"].get("activity") == "kitchen"]
lines = [
    f"# E20 — are K2's notes true to the video? ({RUN.name}, {MID}, {args.standard} standard)", "",
    f"Judge `{args.judge}` sees 3 frames of each memory segment and K2's note, never the recipe "
    "or gold. Segment-level, unweighted.", "",
    "| Segments | n | Action correct | partly | wrong | Food correct | Kitchen (not recipe) activity |",
    "|---|---|---|---|---|---|---|",
    row("All sampled", recs), row("During a gold step", during),
    row("Between gold steps", between), row("Judge: recipe activity", recipe),
    row("Judge: other kitchen activity", kitchen), "",
    f"**`now` questions** (pass 1 step judge): {len(nows)} with a sampled segment; scored 0 by the "
    f"step judge: {len(red)}; of those, the note is **correct to the video** for "
    f"{len(red_true)} ({len(red_true) / max(1, len(red)):.0%}), {len(red_true_kitchen)} of them "
    "during other kitchen activity.", ""]
Path(f"results/e20_note_truth{TAG}.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
if TAG:
    sys.exit(0)  # the author check page is only for the original sample

# ---------------------------------------------------------------- author check page
E = html.escape
cards = []
for r in recs:
    j = r["judge"]
    cards.append(f"""<div class=card data-k="{E(r['key'])}"><img loading=lazy src="frames/{E(r['key'].replace('@', '_'))}.jpg">
<p><b>{E(r['vid'])} {mmss(r['a'])}–{mmss(r['b'])}</b> · gold: {E(r['gold'] or 'between steps')}</p>
<p>K2 action: <b>{E(r['action'])}</b><br>K2 food: {E(r['food'])}</p>
<p class=j>Judge: {E(j.get('what', ''))}<br>action <b>{E(j.get('action', '?'))}</b> · food {E(j.get('food', '?'))} · {E(j.get('activity', '?'))}</p>
<p>Your verdict on K2's action note: <label><input type=radio name="{E(r['key'])}" value=correct>correct</label>
<label><input type=radio name="{E(r['key'])}" value=partly>partly</label>
<label><input type=radio name="{E(r['key'])}" value=wrong>wrong</label></p></div>""")
(OUT / "review.html").write_text(f"""<!doctype html><html><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>E20 note check</title>
<style>:root{{--bg:#fafaf7;--fg:#1d1d1b;--mut:#666;--card:#fff;--line:#ddd}}
@media (prefers-color-scheme:dark){{:root{{--bg:#161615;--fg:#eee;--mut:#aaa;--card:#222;--line:#444}}}}
body{{background:var(--bg);color:var(--fg);font:15px/1.45 system-ui;margin:0 auto;max-width:1000px;padding:16px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px;margin:12px 0}}
img{{width:100%;border-radius:4px}} .j{{color:var(--mut)}} button{{font:inherit;padding:6px 12px}}</style></head><body>
<h1>E20 — is K2's note true to the video?</h1>
<p>Judge the K2 <b>action</b> note against the 3 frames only (not the recipe). Choices are saved in this
browser; when done, press <button id=dl>Download my labels</button> and send me the file.
<span id=count></span></p>{''.join(cards)}
<script>
const K='e20-labels';let L={{}};try{{L=JSON.parse(localStorage.getItem(K)||'{{}}')}}catch(e){{}}
const upd=()=>document.getElementById('count').textContent=Object.keys(L).length+' of {len(recs)} labelled';
document.querySelectorAll('input[type=radio]').forEach(i=>{{if(L[i.name]===i.value)i.checked=true;
 i.onchange=()=>{{L[i.name]=i.value;try{{localStorage.setItem(K,JSON.stringify(L))}}catch(e){{}};upd()}}}});
document.getElementById('dl').onclick=()=>{{const a=document.createElement('a');
 a.href=URL.createObjectURL(new Blob([JSON.stringify(L,null,1)],{{type:'application/json'}}));
 a.download='e20_author_labels.json';a.click()}};upd();
</script></body></html>""")
print(f"Wrote {OUT / 'review.html'}")
