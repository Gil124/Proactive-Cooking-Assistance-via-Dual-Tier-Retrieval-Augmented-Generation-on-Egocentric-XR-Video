"""
Does K2 understand what is happening? (Notes/15; EXPERIMENTS.md E08.)

K2's memory (food / action segments in the model's own words) is read by a fixed text model
that sees ONLY that memory, never the video, the gold or K1, and answers questions generated
from CaptainCook4D's gold. Question types:

  now       At mm:ss, what is the person doing, to which food or object?   (judged 0 / 1 / 2)
  when      When did <gold step> start?                                     (|Δt| ≤ 10 s, 30 s)
  order     Which happened first, A or B?                                   (accuracy, chance 50 %)
  presence  Did the person <gold step of this video | of another video>?    (balanced accuracy)
  error     Does the record show <annotated error | another video's error>? (balanced accuracy)

The question set is generated once per split from gold with a fixed seed and frozen in
results/understanding/questions_{split}.jsonl before any answer is read. Reader and judge are
one fixed model at temperature 0 (config/understanding.yaml); answers are cached per model
and video next to the run's outputs.
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import requests

from k2_bench import segments
from k2_bench.paths import DATASETS, RESULTS, RUNS, load_config

TYPES = ("now", "when", "order", "presence", "error")
VISUAL_ERRORS = {"Technique Error", "Preparation Error", "Temperature Error", "Timing Error",
                 "Measurement Error"}  # order / missing steps need the recipe: Fusion's job
WHEN_TOL_S = (10.0, 30.0)


# ---------------------------------------------------------------- gold → questions
def clean(desc: str) -> str:
    """'Chop-Chop 1/4 medium onion' → 'Chop 1/4 medium onion'."""
    d = re.sub(r"^\s*([A-Za-z]+)\s*-\s*\1\b", r"\1", desc.strip(), flags=re.I)
    d = re.sub(r"^\s*[A-Za-z]+\s*-\s*", "", d) if "-" in d.split(" ")[0] else d
    return d[0].upper() + d[1:] if d else d


def mmss(t: float) -> str:
    t = max(0, int(round(t)))
    return f"{t // 60:02d}:{t % 60:02d}"


def parse_mmss(s) -> float | None:
    if s is None:
        return None
    m = re.search(r"(\d+):(\d{1,2})", str(s))
    return int(m.group(1)) * 60 + int(m.group(2)) if m else None


def _errors() -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    path = DATASETS / "captaincook4d" / "errors.csv"
    with open(path) as f:
        for r in csv.DictReader(f):
            r["t_start"], r["t_end"] = float(r["t_start"]), float(r["t_end"])
            out.setdefault(r["video_id"], []).append(r)
    return out


def _words(d: str) -> set[str]:
    return {w for w in re.findall(r"[a-z]+", d.lower()) if w not in
            {"the", "a", "an", "to", "of", "in", "into", "and", "on", "with", "for", "tsp", "tbsp"}}


def similar(a: str, b: str, at: float = 0.6) -> bool:
    """Jaccard of content words: decoys must not near-duplicate a real step or error."""
    x, y = _words(a), _words(b)
    return bool(x and y) and len(x & y) / len(x | y) >= at


def generate_questions(split: str = "dev", seed: int = 0) -> list[dict]:
    rng = np.random.default_rng(seed)
    vids = load_config("splits")["captaincook4d"][split]
    gold = segments.load()
    errs = _errors()
    all_desc = sorted({clean(s["source_label"]) for v in gold.values() for s in v})
    all_errs = [e for v in errs.values() for e in v
                if e["tag"] in VISUAL_ERRORS and e["description"]]
    qs: list[dict] = []

    def add(vid, typ, q, **kw):
        qs.append({"qid": f"{vid}/{typ}/{sum(x['video'] == vid and x['type'] == typ for x in qs)}",
                   "video": vid, "type": typ, "question": q, **kw})

    for vid in vids:
        steps = [s for s in gold.get(vid, []) if s["t_end"] > s["t_start"]]
        desc = [clean(s["source_label"]) for s in steps]
        # now: midpoints of steps of at least 8 s
        long_ = [i for i, s in enumerate(steps) if s["t_end"] - s["t_start"] >= 8]
        for i in sorted(rng.choice(long_, min(12, len(long_)), replace=False)):
            s = steps[i]
            t = (s["t_start"] + s["t_end"]) / 2
            add(vid, "now", f"At {mmss(t)}, what is the person doing, and to which food or "
                "object?", gold=desc[i], t=round(t, 2))
        # when: steps whose description is unique in this video
        uniq = [i for i, d in enumerate(desc) if desc.count(d) == 1
                and steps[i]["t_end"] - steps[i]["t_start"] >= 4]
        for i in sorted(rng.choice(uniq, min(8, len(uniq)), replace=False)):
            add(vid, "when", f"When did this start: \"{desc[i]}\"? Give a time mm:ss.",
                gold=mmss(steps[i]["t_start"]), t=round(steps[i]["t_start"], 2))
        # order: pairs at least 20 s apart, A/B position random
        pairs = [(i, j) for i in range(len(steps)) for j in range(i + 1, len(steps))
                 if steps[j]["t_start"] - steps[i]["t_end"] >= 20 and desc[i] != desc[j]]
        for k in rng.choice(len(pairs), min(8, len(pairs)), replace=False) if pairs else []:
            i, j = pairs[k]
            a, b = (i, j) if rng.random() < 0.5 else (j, i)
            add(vid, "order", f"Which happened first? A: \"{desc[a]}\" or B: \"{desc[b]}\". "
                "Answer A or B.", gold="A" if a == i else "B")
        # presence: 5 steps of this video (yes), 5 steps of other egg videos not done here (no)
        here = sorted(set(desc))
        others = [d for d in all_desc if not any(similar(d, x) for x in desc)]
        for d in rng.choice(here, min(5, len(here)), replace=False):
            add(vid, "presence", f"Did the person do this: \"{d}\"? Answer yes or no.",
                gold="yes")
        for d in rng.choice(others, min(5, len(others)), replace=False):
            add(vid, "presence", f"Did the person do this: \"{d}\"? Answer yes or no.",
                gold="no")
        # error: annotated visual errors (yes) and same-category errors of other videos (no)
        mine = [e for e in errs.get(vid, []) if e["tag"] in VISUAL_ERRORS and e["description"]
                and e["t_start"] >= 0]
        for e in mine[:6]:
            add(vid, "error", f"During \"{clean(e['step'])}\" (around {mmss(e['t_start'])}–"
                f"{mmss(e['t_end'])}), does the record show this: \"{e['description']}\"? "
                "Answer yes or no.", gold="yes", tag=e["tag"])
            pool = [x for x in all_errs if x["video_id"] != vid and x["tag"] == e["tag"]
                    and not any(similar(x["description"], y["description"])
                                for y in errs.get(vid, []))]
            if pool:
                x = pool[rng.integers(len(pool))]
                add(vid, "error", f"During \"{clean(e['step'])}\" (around {mmss(e['t_start'])}"
                    f"–{mmss(e['t_end'])}), does the record show this: \"{x['description']}\"? "
                    "Answer yes or no.", gold="no", tag=e["tag"])
    return qs


def questions(split: str = "dev") -> list[dict]:
    """Frozen question set: generated once, then always read from results/."""
    path = RESULTS / "understanding" / f"questions_{split}.jsonl"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("".join(json.dumps(q) + "\n" for q in generate_questions(split)))
    return [json.loads(line) for line in open(path)]


# ---------------------------------------------------------------- memory → text
def memory_text(mem: dict) -> str | None:
    """K2's memory as a time-stamped log, in the model's own words. None if it has no words."""
    rows = []
    for track in [t for t in mem["tracks"] if t != "scene"]:
        for s in mem["tracks"].get(track, []):
            if s.get("text"):
                rows.append((s["t_start"], s["t_end"], track.upper(), s["text"].strip()))
    if not rows:
        return None
    rows.sort(key=lambda r: (r[0], r[2]))
    return "\n".join(f"[{mmss(a)}–{mmss(b)}] {k}: {txt}" for a, b, k, txt in rows)


def calls_text(model_dir, vid: str) -> str | None:
    """Every VLM observation at its own time (consecutive repeats per field dropped).

    Reader-log variant `calls`: what the reader would see if K2 kept each observation instead
    of one text per merged segment (a segment shows only its first description)."""
    rows, last, end_t = [], {}, 0.0
    for line in open(model_dir / f"{vid}.jsonl"):
        r = json.loads(line)
        end_t = r["t"]
        for field, txt in (r.get("obs", {}).get("text") or {}).items():
            txt = (txt or "").strip()
            if field in ("raw", "changed") or not r.get("called") or not txt or last.get(field) == txt:
                continue
            last[field] = txt
            rows.append([r["t"], end_t, field.upper(), txt])
    if not rows:
        return None
    for k, row in enumerate(rows):  # a line holds until the next line of its kind (same format as segments)
        nxt = next((x[0] for x in rows[k + 1:] if x[2] == row[2]), end_t)
        row[1] = nxt
    rows.sort(key=lambda r: (r[0], r[2]))
    return "\n".join(f"[{mmss(a)}–{mmss(b)}] {k}: {txt}" for a, b, k, txt in rows)


def look_text(model_dir, vid: str, mem: dict) -> str | None:
    """Reader-log variant `look` (E18): K2's memory plus the kept frames looked at again for the
    questions, as `ACTION (looked again)` lines at their own time ({video}.look.json)."""
    base = memory_text(mem)
    path = model_dir / f"{vid}.look.json"
    if base is None or not path.exists():
        return base
    rows = [ln for ln in base.splitlines()]
    for t, txt in json.loads(path.read_text()):
        rows.append(f"[{mmss(t)}–{mmss(t)}] ACTION (looked again): {txt.strip()}")
    rows.sort(key=lambda r: parse_mmss(r) or 0)
    return "\n".join(rows)


def log_mode() -> str:
    """K2_READER_LOG: `segments` (K2's memory, default), `calls` (every observation) or
    `look` (memory + kept frames looked at again, E18)."""
    return os.environ.get("K2_READER_LOG", "segments")


# ---------------------------------------------------------------- reader and judge
READER = """You are reading a time-stamped log written by an automatic camera-based observer \
of a person cooking. The log is ALL you know: you cannot see the video. FOOD lines describe \
the food in view; ACTION lines describe what the person's hands are doing; each line covers \
the time range in brackets. ITEMS lines (if present) list things in use with their state.

Answer every question using only the log. Do not guess from what a recipe would usually \
contain. The log is meant to be a complete record of the session: for yes/no questions \
("did the person do...", "does the record show..."), answer "no" when the log shows no sign \
of it. For other questions, say "unknown" if the log does not contain the information.

LOG
{log}

QUESTIONS
{questions}

Reply with a JSON list only, one object per question, in the same order:
[{{"qid": "...", "answer": "<short answer>", "choice": "<A|B|yes|no|unknown or empty>", \
"time": "<mm:ss or empty>", "evidence": "<the log line(s) you used, or empty>"}}]"""

# E122: the reader's instructions reworded (K2_PARA=1); WHEN_FROM, the LOG / QUESTIONS layout and the reply template kept verbatim
READER_PARA = """Below is a log with time stamps, produced by an automatic observer that watches a person cook \
through a camera. You only have this log; the video is not available to you. Each line covers the time range in \
brackets: FOOD lines say what food is in view, ACTION lines what the hands are doing, and ITEMS lines (when present) \
list the things in use and their state.

Use the log alone to answer each question, not what a recipe usually involves. Treat the log as a complete record: \
for a yes/no question ("did the person do...", "does the record show..."), answer "no" if nothing in the log points \
to it. For any other question, """ + READER[READER.index('say "unknown" if the log'):]

JUDGE = """Score how well each ANSWER describes what is happening, against the GOLD \
description written by a human annotator of a cooking video.

2 = the action and the food/object both match the gold (synonyms and extra detail are fine)
1 = only one of them matches, or the answer is correct but much vaguer than the gold
0 = wrong, or "unknown"

ITEMS
{items}

Reply with a JSON list only: [{{"qid": "...", "score": 0|1|2, "why": "<a few words>"}}]"""


WHEN_FROM = 'say "unknown" if the log does not contain the information.'
WHEN_GUESS = (' For "when did this start" questions, never answer "unknown": give the start time of the log line '
              'that best matches, even if unsure.')  # E88
NOW_GUESS = (' For "what is the person doing" questions, never answer "unknown": describe the most likely action and '
             'food or object from the log lines nearest that time, even if unsure.')  # E90
NOW_LATEST = (' For "what is the person doing at mm:ss" questions, first find the ACTION and FOOD lines whose time range '
              'contains that time, or else the last ones before it; answer with the action and the food or object those '
              'lines name.')  # E95
LIKELY = (' For yes/no questions, also add "likelihood": a number from 0 to 100, how likely it is that the true answer '
          'is yes, given the log.')  # E91
LIKELY_FROM = '"evidence": "<the log line(s) you used, or empty>"'


def _cfg() -> dict:
    """K2_READER=local:<hf id> swaps in a local MLX reader / judge (E29): no API, answers cached
    in separate files (`.L<name>` suffix), so DeepSeek's are never overwritten."""
    cfg = load_config("understanding")
    r = os.environ.get("K2_READER", "")
    if r.startswith("local:"):
        hf = r.split(":", 1)[1]
        think = os.environ.get("K2_THINK") == "1"  # E80: thinking on, more tokens, own cache files
        return {"model": r, "local": hf, "reasoning": "think" if think else None, "max_tokens": 16000 if think else 8000,
                "think": think, "single": os.environ.get("K2_SINGLE") == "1",  # E81: one question per reader call
                "slug": ".L" + re.sub(r"[^a-z0-9]+", "", hf.split("/")[-1].lower())[:16] + ("t" if think else "")
                + ("s" if os.environ.get("K2_SINGLE") == "1" else "") + ("y" if os.environ.get("K2_BYTYPE") == "1" else "") + {"1": "r", "emb": "re"}.get(os.environ.get("K2_RETRIEVE", ""), "") + ("w" if os.environ.get("K2_WHEN") == "1" else "") + {"1": "n", "2": "m"}.get(os.environ.get("K2_NOW", ""), "") + ("p" if os.environ.get("K2_LIKELY") == "1" else "") + ("q" if os.environ.get("K2_PARA") == "1" else ""),
                "para": os.environ.get("K2_PARA") == "1",  # E122: reworded reader instructions
                "bytype": os.environ.get("K2_BYTYPE") == "1",  # E82: one call per question type (no cross-type hints)
                "retrieve": os.environ.get("K2_RETRIEVE") in ("1", "emb"),
                "emb": os.environ.get("K2_RETRIEVE") == "emb",
                "when": os.environ.get("K2_WHEN") == "1",  # E88: `when` questions only, never "unknown"
                "now": os.environ.get("K2_NOW") in ("1", "2"),  # E90 (withdrawn) / E95: `now` questions only
                "now_latest": os.environ.get("K2_NOW") == "2",  # E95: answer from the lines at or before the asked time
                "likely": os.environ.get("K2_LIKELY") == "1"}  # E91: presence / error only, with a 0-100 likelihood  # E87: content tier by MiniLM similarity  # E85: per question, step log + retrieved notes only
    return cfg


_LOCAL: dict = {}
_LOCK = threading.Lock()


def _local_chat(cfg: dict, prompt: str) -> str:
    """Local reader on Apple silicon, thinking off (with thinking the 9B runs past 12k tokens)."""
    with _LOCK:
        if cfg["local"] not in _LOCAL:
            from mlx_vlm import generate, load
            from mlx_vlm.prompt_utils import apply_chat_template
            model, proc = load(cfg["local"])
            _LOCAL.clear()
            _LOCAL[cfg["local"]] = (model, proc, generate, apply_chat_template)
        model, proc, generate, template = _LOCAL[cfg["local"]]
        p = template(proc, model.config, prompt, num_images=0, enable_thinking=cfg.get("think", False))
        kw = {}
        if cfg.get("single") and not cfg.get("retrieve") and "QUESTIONS\n" in p:  # E84: reuse the log's prefill across one-question calls
            kw["prompt_cache_state"] = _prefix_state(model, proc, generate, p[: p.index("QUESTIONS\n") + 10])
        out = generate(model, proc, p, max_tokens=cfg["max_tokens"], temperature=0.0,
                       verbose=False, **kw)
        return getattr(out, "text", out).split("</think>")[-1]


_PREFIX: dict = {}


def _clone_cache(cache: list) -> list:
    """Independent copy of an mlx cache list (arrays copied, so later in-place updates do not reach the snapshot)."""
    import copy
    import mlx.core as mx

    def cp(x):
        if isinstance(x, (list, tuple)):
            return type(x)(cp(y) for y in x)
        return mx.array(x) if isinstance(x, mx.array) else x
    out = []
    for c in cache:
        n = copy.copy(c)
        n.state = cp(c.state)
        try:
            n.meta_state = c.meta_state
        except (AttributeError, ValueError):
            pass
        out.append(n)
    return out


def _prefix_state(model, proc, generate, prefix: str):
    """E84: a PromptCacheState holding exactly the prompt up to the questions (the log), restored fresh for each call.

    Qwen3.5's linear-attention caches cannot be trimmed, so mlx-vlm's own prefix reuse falls back to a cold prefill; a
    snapshot taken right after the prefix (max_tokens=1) needs no trim. Checked on 16_10's dense log: identical answers,
    6.7 s instead of 63.8 s per question (EXPERIMENTS.md E84)."""
    from mlx_vlm.generate.common import PromptCacheState
    if _PREFIX.get("text") != prefix:
        st = PromptCacheState()
        generate(model, proc, prefix, max_tokens=1, temperature=0.0, verbose=False, prompt_cache_state=st)
        _PREFIX.clear()
        n = max(int(getattr(c, "offset", 0) or 0) for c in st.cache)  # the prefix only, not the one sampled token
        _PREFIX.update(text=prefix, cache=_clone_cache(st.cache), ids=list(st.token_ids)[:n])
    st = PromptCacheState()
    st.cache, st.token_ids = _clone_cache(_PREFIX["cache"]), list(_PREFIX["ids"])
    return st


def _chat(prompt: str) -> str:
    cfg = _cfg()
    if cfg.get("local"):
        return _local_chat(cfg, prompt)
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        raise SystemExit("OPENROUTER_API_KEY not set (k2/.env or k1/.env)")
    body = {"model": cfg["model"], "temperature": 0, "max_tokens": cfg["max_tokens"],
            "messages": [{"role": "user", "content": prompt}]}
    if cfg.get("reasoning"):
        body["reasoning"] = cfg["reasoning"]
    if cfg.get("provider"):
        body["provider"] = cfg["provider"]
    for attempt in range(8):
        try:
            r = requests.post("https://openrouter.ai/api/v1/chat/completions",
                              headers={"Authorization": f"Bearer {key}"}, json=body,
                              timeout=300)
        except requests.RequestException:
            time.sleep(min(60, 2 ** attempt))
            continue
        if r.status_code in (429, 500, 502, 503, 504):
            time.sleep(min(60, 2 ** attempt))
            continue
        r.raise_for_status()
        return r.json()["choices"][0]["message"].get("content") or ""
    raise RuntimeError("reader: OpenRouter kept failing")


def parse_json_list(text: str) -> list[dict]:
    m = re.search(r"\[.*\]", text, flags=re.S)
    if m:
        try:
            out = json.loads(m.group(0))
            return [x for x in out if isinstance(x, dict)]
        except json.JSONDecodeError:
            pass
    # E29: local readers sometimes write \' or stop mid-list (cut off): keep every whole object
    out = []
    for obj in re.findall(r"\{[^{}]*\}", text, flags=re.S):
        try:
            out.append(json.loads(obj.replace("\\'", "'")))
        except json.JSONDecodeError:
            continue
    return [x for x in out if isinstance(x, dict)]


def _qhash(qs: list[dict]) -> str:
    return hashlib.sha256(json.dumps(qs, sort_keys=True).encode()).hexdigest()[:12]


RETRIEVE = {"window_s": 30, "top": 8}  # E85


EMB = "sentence-transformers/all-MiniLM-L6-v2"  # E87
_EMB: dict = {}


def _embed(texts: list[str]):
    """E87: MiniLM sentence embeddings on the CPU (unit length); the log's lines are cached per log."""
    if "model" not in _EMB:
        from sentence_transformers import SentenceTransformer
        _EMB["model"] = SentenceTransformer(EMB, device="cpu")
    return _EMB["model"].encode(texts, normalize_embeddings=True, batch_size=128)


def retrieve(log: str, question: str, emb: bool = False) -> str:
    """E85, dual tier: every STEP line (the K1 step log) plus the K2 notes near the question's times
    (±30 s) or among the 8 best word matches to each quoted step. Lines stay in time order."""
    lines = log.splitlines()
    span = [(parse_mmss(m.group(1)), parse_mmss(m.group(2) or m.group(1)))
            for m in re.finditer(r"\[(\d+:\d\d)(?:–(\d+:\d\d))?\]", "\n".join(lines))]
    quoted = re.findall(r'"([^"]+)"', question) or [question]
    times = [parse_mmss(x) for x in re.findall(r"\d+:\d\d", re.sub(r'"[^"]*"', "", question))]
    w = RETRIEVE["window_s"]
    keep = {i for i, l in enumerate(lines) if "] STEP:" in l}
    lo_hi = (min(times) - w, max(times) + w) if times else None
    if lo_hi:
        keep |= {i for i, (a, b) in enumerate(span) if b >= lo_hi[0] and a <= lo_hi[1]}
    if emb:  # E87: the content tier by meaning, not shared words ("cilantro" ~ "herbs", "chop" ~ "cutting")
        if _EMB.get("log") != log:
            _EMB.update(log=log, lines=_embed([l.split("] ", 1)[-1] for l in lines]))
        for v in _embed(quoted):
            keep |= {int(i) for i in np.argsort(-(_EMB["lines"] @ v), kind="stable")[: RETRIEVE["top"]]}
        quoted = []
    for qt in quoted:
        qw = _words(qt)
        sc = [(len(qw & _words(l.split("] ", 1)[-1])), -i) for i, l in enumerate(lines)]
        best = sorted((x for x in sc if x[0] > 0), reverse=True)[:RETRIEVE["top"]]
        keep |= {-i for _, i in best}
    return "\n".join(lines[i] for i in sorted(keep)) or "(no matching log lines)"


def answer_video(run_id: str, mid: str, vid: str, qs: list[dict], pass_no: int = 1) -> dict | None:
    """Reader + judge for one model and video; cached in {vid}.understanding.json."""
    model_dir = RUNS / run_id / mid
    mode = log_mode()
    cfg = _cfg()
    suffix = (("" if mode == "segments" else f".{mode}") + ("" if pass_no == 1 else f".p{pass_no}")
              + cfg.get("slug", ""))
    out = model_dir / f"{vid}.understanding{suffix}.json"
    if cfg.get("when"):
        qs = [q for q in qs if q["type"] == "when"]
    if cfg.get("now"):
        qs = [q for q in qs if q["type"] == "now"]
    if cfg.get("likely"):
        qs = [q for q in qs if q["type"] in ("presence", "error")]
    tag = {"questions": _qhash(qs), "model": cfg["model"], "reasoning": cfg.get("reasoning")}
    if mode != "segments":
        tag["log"] = mode
    if cfg.get("single"):
        tag["single"] = True
    if cfg.get("bytype"):
        tag["bytype"] = True
    if cfg.get("retrieve"):
        tag["retrieve"] = {**RETRIEVE, **({"emb": EMB} if cfg.get("emb") else {})}
    if pass_no > 1:  # independent re-read of the same memory (reader is not repeatable)
        tag["pass"] = pass_no
    mem_path = model_dir / f"{vid}.memory.json"
    if out.exists():
        cached = json.loads(out.read_text())
        if cached.get("tag") == tag and cached.get("memory_mtime") == mem_path.stat().st_mtime:
            return cached
    mem = json.loads(mem_path.read_text())
    log = {"segments": lambda: memory_text(mem), "calls": lambda: calls_text(model_dir, vid),
           "look": lambda: look_text(model_dir, vid, mem)}[mode]()
    if log is None:
        return None
    if cfg.get("single") or cfg.get("bytype"):  # E81: each question on its own; E82: each type's questions together
        groups = ([[q] for q in qs] if cfg.get("single") else
                  [[q for q in qs if q["type"] == t] for t in dict.fromkeys(q["type"] for q in qs)])
        logs = [retrieve(log, g[0]["question"], cfg.get("emb", False)) if cfg.get("retrieve") else log for g in groups]
        head = (READER_PARA if cfg.get("para") else READER).replace(WHEN_FROM, WHEN_FROM + (WHEN_GUESS if cfg.get("when") else "") + (NOW_LATEST if cfg.get("now_latest") else NOW_GUESS if cfg.get("now") else "")
                                     + (LIKELY if cfg.get("likely") else ""))
        if cfg.get("likely"):  # E91: the field must be in the reply template, or the reader leaves it out
            head = head.replace(LIKELY_FROM, LIKELY_FROM + ', "likelihood": <0-100>')
        raws, secs = [], []
        for g, lg in zip(groups, logs):
            t0 = time.time()
            raws.append(_chat(head.format(log=lg, questions="\n".join(f"{q['qid']}: {q['question']}" for q in g))))
            secs.append(round(time.time() - t0, 2))  # E86: reader seconds per call
        raw = "\n".join(raws)
        answers = {}
        for g, rq in zip(groups, raws):
            got = parse_json_list(rq)
            if len(g) == 1 and got:
                answers[g[0]["qid"]] = {**got[0], "qid": g[0]["qid"]}
            elif len(g) > 1:
                answers.update({a.get("qid"): a for a in got})
    else:
        qtext = "\n".join(f"{q['qid']}: {q['question']}" for q in qs)
        raw = _chat(READER.format(log=log, questions=qtext))
        answers = {a.get("qid"): a for a in parse_json_list(raw)}
        secs = []
    now = [q for q in qs if q["type"] == "now"]
    judged = {}
    if now:
        items = "\n".join(f"{q['qid']}: GOLD: {q['gold']} | ANSWER: "
                          f"{answers.get(q['qid'], {}).get('answer', 'unknown')}" for q in now)
        raw_j = _chat(JUDGE.format(items=items))
        judged = {j.get("qid"): j for j in parse_json_list(raw_j)}
    else:
        raw_j = ""
    result = {"tag": tag, "memory_mtime": mem_path.stat().st_mtime, "log": log,
              "answers": answers, "judged": judged, "raw_reader": raw, "raw_judge": raw_j, "reader_secs": secs}
    out.write_text(json.dumps(result, indent=1))
    return result


# ---------------------------------------------------------------- scoring
def score_one(q: dict, a: dict | None, j: dict | None) -> float | None:
    """1 correct, 0 wrong, partial for `now`; None never (unknown counts as wrong)."""
    a = a or {}
    if q["type"] == "now":
        s = (j or {}).get("score", 0)
        return float(s) / 2 if isinstance(s, (int, float)) else 0.0
    if q["type"] == "when":
        t = parse_mmss(a.get("time")) or parse_mmss(a.get("answer"))
        return None if t is None else abs(t - q["t"])  # seconds; scored by tolerance
    choice = str(a.get("choice") or a.get("answer") or "").strip().lower()
    first = re.sub(r"[^a-z]", "", choice.split()[0]) if choice else ""
    choice = first if first in ("a", "b", "yes", "no") else "unknown"
    return 1.0 if choice == q["gold"].lower() else 0.0


def summarise(qs: list[dict], results: dict[str, dict]) -> dict:
    """results: video → understanding.json content. Per-type scores in [0, 1]."""
    per: dict[str, list] = {t: [] for t in TYPES}
    yes_no = {"presence": {"yes": [], "no": []}, "error": {"yes": [], "no": []}}
    abstain, answered, onset = [], {"when": [], "order": []}, []
    for q in qs:
        r = results.get(q["video"])
        if r is None:
            continue
        a, j = r["answers"].get(q["qid"]), r["judged"].get(q["qid"])
        s = score_one(q, a, j)
        abstain.append(str((a or {}).get("choice") or (a or {}).get("answer") or "unknown")
                       .lower().startswith("unknown"))
        if q["type"] == "when" and s is not None:
            answered["when"].append(s <= WHEN_TOL_S[0])
        if q["type"] == "when":  # streaming onset window, EgoSDQES [T38]: −5 s to +10 s
            tp = parse_mmss((a or {}).get("time")) or parse_mmss((a or {}).get("answer"))
            onset.append(tp is not None and -5 <= tp - q["t"] <= 10)
        if q["type"] == "order" and str((a or {}).get("choice") or "").strip().lower()[:1] in "ab" \
                and str((a or {}).get("choice") or "").strip():
            answered["order"].append(s)
        if q["type"] in yes_no:
            yes_no[q["type"]][q["gold"]].append(s)
        per[q["type"]].append(s)
    out = {"n_questions": sum(len(v) for v in per.values()),
           "abstain_rate": float(np.mean(abstain)) if abstain else None}
    now = per["now"]
    out["now"] = float(np.mean(now)) if now else None
    w = per["when"]
    for tol in WHEN_TOL_S:
        out[f"when_{tol:g}s"] = (float(np.mean([e is not None and e <= tol for e in w]))
                                 if w else None)
    errs = [e for e in w if e is not None]
    out["when_median_err_s"] = float(np.median(errs)) if errs else None
    out["when_onset"] = float(np.mean(onset)) if onset else None
    out["order"] = float(np.mean(per["order"])) if per["order"] else None
    # among answered only: separates "not in the memory" from "in the memory but wrong"
    for t in ("when", "order"):
        n_all = len(per[t])
        out[f"{t}_answered_rate"] = len(answered[t]) / n_all if n_all else None
        out[f"{t}_when_answered"] = float(np.mean(answered[t])) if answered[t] else None
    for t in ("presence", "error"):
        y, n = yes_no[t]["yes"], yes_no[t]["no"]
        out[t] = (float(np.mean(y) + np.mean(n)) / 2) if y and n else None
        out[f"{t}_recall"] = float(np.mean(y)) if y else None
        out[f"{t}_false_yes"] = 1 - float(np.mean(n)) if n else None
    parts = [out["now"], out["when_10s"], out["order"], out["presence"], out["error"]]
    out["understanding"] = (float(np.mean([p for p in parts if p is not None]))
                            if any(p is not None for p in parts) else None)
    return out


def bootstrap(qs: list[dict], results: dict[str, dict], n: int = 1000,
              seed: int = 0) -> list[float] | None:
    """95 % interval of the understanding score, resampling videos (the unit of variation)."""
    vids = sorted(results)
    if len(vids) < 3:
        return None
    rng = np.random.default_rng(seed)
    by_vid = {v: [q for q in qs if q["video"] == v] for v in vids}
    vals = []
    for _ in range(n):
        pick = rng.choice(vids, len(vids), replace=True)
        rq, rr = [], {}
        for k, v in enumerate(pick):  # rename duplicates so each draw counts
            key = f"{v}#{k}"
            rr[key] = {**results[v], "answers": {f"{key}|{q}": a for q, a in results[v]["answers"].items()},
                       "judged": {f"{key}|{q}": j for q, j in results[v]["judged"].items()}}
            rq += [{**q, "video": key, "qid": f"{key}|{q['qid']}"} for q in by_vid[v]]
        s = summarise(rq, rr)["understanding"]
        if s is not None:
            vals.append(s)
    return [float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))] if vals else None


CHANCE = {"now": 0.0, "when_10s": None, "order": 0.5, "presence": 0.5, "error": 0.5}


def _mean_summaries(sums: list[dict]) -> dict:
    """Average every numeric metric over reader passes; keep the per-pass understanding."""
    out = {}
    for k in sums[0]:
        vals = [x.get(k) for x in sums]
        num = [v for v in vals if isinstance(v, (int, float))]
        out[k] = float(np.mean(num)) if num and len(num) == len(vals) else vals[0]
    out["pass_understanding"] = [x["understanding"] for x in sums]
    return out


def evaluate(run_id: str, split: str = "dev", models: list[str] | None = None,
             workers: int = 4, passes: int = 1) -> dict:
    from k2_bench.post import post_run

    post_run(run_id)
    meta = json.loads((RUNS / run_id / "meta.json").read_text())
    qs = [q for q in questions(split) if q["video"] in meta["videos"]]
    by_vid: dict[str, list[dict]] = {}
    for q in qs:
        by_vid.setdefault(q["video"], []).append(q)
    mids = [m for m in meta["models"] if not models or m in models]
    jobs = [(m, v) for m in mids for v in by_vid
            if (RUNS / run_id / m / f"{v}.memory.json").exists()]
    jobs = [(m, v, p) for p in range(1, passes + 1) for m, v in jobs]
    with ThreadPoolExecutor(workers) as pool:
        done = list(pool.map(lambda mvp: (mvp, answer_video(run_id, mvp[0], mvp[1],
                                                            by_vid[mvp[1]], mvp[2])), jobs))
    per_pass: dict[int, dict[str, dict]] = {}
    for (m, v, p), r in done:
        if r is not None:
            per_pass.setdefault(p, {}).setdefault(m, {})[v] = r
    per_model = per_pass.get(1, {})
    summary = {"run_id": run_id, "split": split, "reader": _cfg()["model"], "log": log_mode(),
               "questions": _qhash(qs), "n_questions": len(qs),
               "passes": passes,
               "models": {m: {**_mean_summaries([summarise(qs, per_pass[p][m])
                                                 for p in sorted(per_pass) if m in per_pass[p]]),
                              "ci95": bootstrap(qs, per_model[m])}
                          for m in mids if m in per_model},
               "no_words": [m for m in mids if m not in per_model]}
    dest = RESULTS / "runs" / run_id
    dest.mkdir(parents=True, exist_ok=True)
    slug = _cfg().get("slug", "")
    (dest / f"understanding{slug}.json").write_text(json.dumps(summary, indent=1))
    (dest / f"understanding{slug}.md").write_text(report(summary, meta))
    if slug:  # local reader (E29): the HTML pages stay DeepSeek's
        return summary
    from k2_bench.understanding_html import write_pages

    write_pages(run_id, meta, qs, per_model, summary)
    return summary


def report(summary: dict, meta: dict) -> str:
    pct = lambda v: "-" if v is None else f"{v:.0%}"  # noqa: E731
    lines = [f"# Understanding — run {summary['run_id']}", "",
             f"K2's memory read by `{summary['reader']}` (text only, no video, no gold); "
             f"{summary['n_questions']} frozen questions from CaptainCook4D gold "
             f"(`results/understanding/questions_{summary['split']}.jsonl`, "
             f"{summary['questions']}). Notes/15.", "",
             "| Model | Understanding (95 % CI, videos resampled) | Now (what is happening) | When ±10 s | ±30 s | Median "
             "error | Order (chance 50 %) | Presence (bal.) | Error events (bal.) | Error "
             "recall | Says unknown | Order when answered | When ±10 s when answered | Onset −5/+10 s | "
             "Presence recall / false yes |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    rows = sorted(summary["models"].items(), key=lambda kv: -(kv[1]["understanding"] or 0))
    for m, s in rows:
        med = "-" if s["when_median_err_s"] is None else f"{s['when_median_err_s']:.0f} s"
        ci = s.get("ci95")
        ci_txt = f" ({ci[0]:.0%}–{ci[1]:.0%})" if ci else ""
        pu = s.get("pass_understanding") or []
        if len(pu) > 1:
            ci_txt += f", passes {'/'.join(f'{x:.0%}' for x in pu)}"
        lines.append(f"| {m} | **{pct(s['understanding'])}**{ci_txt} | {pct(s['now'])} | "
                     f"{pct(s['when_10s'])} | {pct(s['when_30s'])} | {med} | {pct(s['order'])} | "
                     f"{pct(s['presence'])} | {pct(s['error'])} | {pct(s['error_recall'])} | "
                     f"{pct(s['abstain_rate'])} | {pct(s['order_when_answered'])} "
                     f"({pct(s['order_answered_rate'])} answered) | "
                     f"{pct(s['when_when_answered'])} ({pct(s['when_answered_rate'])} answered) | "
                     f"{pct(s.get('when_onset'))} | {pct(s['presence_recall'])} / "
                     f"{pct(s['presence_false_yes'])} |")
    if summary["no_words"]:
        lines += ["", f"No words to read (not scored here): {', '.join(summary['no_words'])}."]
    lines += ["", "Understanding = mean of Now, When ±10 s, Order, Presence and Error events. Onset = "
              "answer within −5 s to +10 s of the true start (EgoSDQES streaming recall). "
              "Per-video pages: `understanding/index.html`."]
    return "\n".join(lines) + "\n"
