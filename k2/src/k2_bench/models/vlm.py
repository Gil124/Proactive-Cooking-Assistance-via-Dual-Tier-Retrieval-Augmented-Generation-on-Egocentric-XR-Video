"""
VLMs as K2 observers (pattern 5, Notes/13).

Per called frame: one prompt (config/k2_observe.yaml) → a short answer in the model's own
words, split into fields (food, action). K2 keeps the text as is; it is never parsed into K1
labels here. VLMs run on gated frames at most `max_rate_fps` times per second of video.
"""

from __future__ import annotations

import base64
import io
import os
import re

import numpy as np
from PIL import Image

from k2_bench.models.base import ModelNotAvailable, Observation, Observer
from k2_bench.paths import load_config


def observe_config(variant: str | None = None) -> dict:
    """Prompt and fields for VLM observers: the default, or a variant (E08). The run sets
    K2_OBSERVE so every observer in it uses the same one."""
    import os

    cfg = load_config("k2_observe")
    name = variant or os.environ.get("K2_OBSERVE") or "default"
    return cfg if name == "default" else {**cfg, **cfg["variants"][name]}


def split_fields(answer: str, fields: list[str]) -> dict[str, str]:
    """'Food: soft wet curds\nAction: stirring' → {food: ..., action: ...}. Missing → ''."""
    clean = answer.replace("**", "").strip()
    labels = "|".join(map(re.escape, fields))
    # a label that follows "; " on the same line starts a new field too
    clean = re.sub(rf"(?i)[;,]\s*(?=({labels})\s*:)", "\n", clean)
    out = {}
    for f in fields:
        # a field runs from its label to the next field label at a line start
        m = re.search(rf"(?ims)^\s*[-*]?\s*{f}\s*:\s*(.+?)(?=^\s*[-*]?\s*(?:{labels})\s*:|\Z)",
                      clean)
        out[f] = " ".join(m.group(1).split()).strip() if m else ""
    first = re.search(rf"(?im)^\s*[-*]?\s*(?:{labels})\s*:", clean)
    if any(out.values()) and not out[fields[0]] and first and first.start() > 0:
        # unlabelled text before the first label is the first field
        out[fields[0]] = " ".join(clean[: first.start()].split()).strip(" ;")[:300]
    if not any(out.values()) and clean:
        # No field labels: one line per field in order; extra lines belong to the first.
        lines = [ln.strip(" -*") for ln in clean.splitlines() if ln.strip()]
        extra = max(0, len(lines) - len(fields))
        if lines:
            out[fields[0]] = " ".join(lines[: extra + 1])[:300]
            for f, ln in zip(fields[1:], lines[extra + 1:]):
                out[f] = ln[:160]
    return out


class _VLM(Observer):
    def __init__(self, spec: dict, device: str):
        super().__init__(spec, device)
        cfg = observe_config()
        self.prompt, self.fields = cfg["vlm_prompt"], cfg["vlm_fields"]
        self.max_tokens = max(cfg["vlm_max_tokens"], spec["checkpoint"].get("max_tokens", 0))
        self.with_previous = bool(cfg.get("with_previous"))  # E14: show the previous note
        self._previous = None
        self.anchor_cfg = cfg.get("anchor")  # E21: numbered menu of known things
        self.registry = None
        self.t_now = 0.0  # set by the runner before each call (video time)
        self.video = None  # set by the runner before reset() (E33 per-video item list)
        self.item_cfg = cfg.get("item_list")  # E33: the user's known foods and tools
        self.hint_cfg = cfg.get("verb_hints")  # E37c: a light model's top-3 verbs at this time
        self.grid = cfg.get("grid")  # E37d: offsets (s) of the moments tiled 2×2 into one image
        self.history = None  # set by the runner before each call: recent (t, frame) pairs
        self.sequential = self.with_previous or bool(self.anchor_cfg)
        self.reset()

    def reset(self) -> None:
        """New video: no previous note, empty registry."""
        self._previous = None
        if self.anchor_cfg:
            from k2_bench.anchor import Registry

            self.registry = Registry(**self.anchor_cfg)

    def _items(self) -> list[str]:
        if self.video is None:
            raise RuntimeError("item_list variant needs the runner to set model.video")
        return _item_lists(self.item_cfg["file"])[self.video][self.item_cfg["key"]]

    def _hints(self) -> list[str]:
        import bisect

        rows = _item_lists(self.hint_cfg["file"])[self.video]
        k = max(0, bisect.bisect_right([r[0] for r in rows], self.t_now) - 1)
        words = self.hint_cfg["words"]
        return list(dict.fromkeys(words.get(v, v) for v in rows[k][1]))

    def observe(self, frame_rgb: np.ndarray) -> Observation:
        prompt = self.prompt
        if self.with_previous:
            prompt = prompt.replace("{previous}", self._previous or "(none: this is the first note)")
        if self.registry is not None:
            prompt = prompt.replace("{menu}", self.registry.menu(self.t_now))
        if self.item_cfg:
            prompt = prompt.replace("{items}", ", ".join(self._items()))
        if self.hint_cfg:
            prompt = prompt.replace("{verbs}", ", ".join(self._hints()))
        self._conf = {}
        if self.grid and self.history:
            frame_rgb = _tile(self.history, self.t_now, self.grid)
        raw = self._ask(frame_rgb, prompt)
        if raw.startswith("[call failed"):
            return Observation(text={"raw": raw})  # no fields: K2 holds the previous one
        fields = split_fields(raw, self.fields)
        if self.with_previous:
            self._previous = "; ".join(f"{f.capitalize()}: {fields[f]}" for f in self.fields
                                       if f != "changed" and fields.get(f))
            if self._previous == "":
                self._previous = None
        if self.registry is not None:
            e = self.registry.update(self.t_now, fields.get("thing", ""))
            fields["item"] = (f"{e.id} ({e.noun})" + (f": {e.state}" if e.state else "")) if e else ""
        return Observation(text={**fields, "raw": raw.strip()[:400]}, measures=self._conf)


def _tile(history, t_now: float, offsets: list[float]) -> np.ndarray:
    """E37d (IG-VLM-style grid): the frames nearest t_now + each offset, in reading order, at half
    size in a 2×2 grid of one frame's size, so the call costs one image's tokens."""
    import cv2

    picks = [min(history, key=lambda p: abs(p[0] - (t_now + o)))[1] for o in offsets]
    h, w = picks[-1].shape[:2]
    small = [cv2.resize(f, (w // 2, h // 2), interpolation=cv2.INTER_AREA) for f in picks]
    return np.vstack([np.hstack(small[:2]), np.hstack(small[2:4])])


@__import__("functools").cache
def _item_lists(path: str) -> dict:
    import json
    from pathlib import Path

    return json.loads(Path(path).read_text())


class HFVisionLanguage(_VLM):
    def __init__(self, spec: dict, device: str):
        super().__init__(spec, device)
        import torch
        from transformers import AutoModelForImageTextToText, AutoProcessor

        hf_id = spec["checkpoint"]["hf_id"]
        self.precision = os.environ.get("K2_PRECISION", spec.get("precision", ["bf16"])[0])
        kwargs = {"torch_dtype": torch.bfloat16}
        if self.precision == "4bit":
            if device != "cuda":
                raise ModelNotAvailable("4-bit needs bitsandbytes on CUDA (the 5090)")
            from transformers import BitsAndBytesConfig
            kwargs["quantization_config"] = BitsAndBytesConfig(load_in_4bit=True)
        self.processor = AutoProcessor.from_pretrained(hf_id)
        self.model = AutoModelForImageTextToText.from_pretrained(hf_id, **kwargs)
        if self.precision != "4bit":
            self.model = self.model.to(device)
        self.model.eval()
        self._torch = torch

    def _ask(self, frame_rgb: np.ndarray, question: str) -> str:
        messages = [{"role": "user", "content": [
            {"type": "image", "image": Image.fromarray(frame_rgb)},
            {"type": "text", "text": question},
        ]}]
        inputs = self.processor.apply_chat_template(
            messages, add_generation_prompt=True, tokenize=True,
            return_dict=True, return_tensors="pt").to(self.model.device)
        with self._torch.no_grad():
            out = self.model.generate(**inputs, max_new_tokens=self.max_tokens, do_sample=False)
        return self.processor.decode(out[0, inputs["input_ids"].shape[1]:],
                                     skip_special_tokens=True)

    def info(self):
        return {"checkpoint": self.spec["checkpoint"], "precision": self.precision}


class MlxVisionLanguage(_VLM):
    """Quantised VLM on Apple silicon (mlx-vlm). Quality runs on the Mac; not reportable latency."""

    def __init__(self, spec: dict, device: str):
        super().__init__(spec, device)
        try:
            from mlx_vlm import generate, load
            from mlx_vlm.prompt_utils import apply_chat_template
        except ImportError as e:
            raise ModelNotAvailable("mlx-vlm not installed (uv sync --extra mlx, Mac only)") from e
        self._generate, self._template = generate, apply_chat_template
        self.model, self.processor = load(spec["checkpoint"]["hf_id"])
        self.config = self.model.config
        self.conf = os.environ.get("K2_CONF") == "1"  # E32b: log token confidence per line
        self.stream = observe_config().get("stream")  # E43a: short continuous context
        self._turns, self._pcs, self._t_prev = [], None, None

    def reset(self) -> None:
        super().reset()
        self._turns, self._pcs, self._t_prev = [], None, None

    def _ask_stream(self, frame_rgb: np.ndarray, question: str) -> str:
        """E43a: one turn of an episode of `turns` calls; earlier frames and answers stay in the chat,
        so mlx-vlm's prompt cache prefills only the new turn. A new episode starts every `turns` calls."""
        from mlx_vlm import stream_generate
        from mlx_vlm.generate import PromptCacheState

        if len(self._turns) >= self.stream["turns"] or self._pcs is None:
            self._turns, self._pcs = [], PromptCacheState()
        q = question
        if self._turns and self._t_prev is not None:
            q = self.stream["lead"].format(dt=round(self.t_now - self._t_prev)) + question
        msgs = []
        for img, qq, a in self._turns:
            msgs += [{"role": "user", "content": [{"type": "image"}, {"type": "text", "text": qq}]},
                     {"role": "assistant", "content": a}]
        msgs.append({"role": "user", "content": [{"type": "image"}, {"type": "text", "text": q}]})
        images = [t[0] for t in self._turns] + [Image.fromarray(frame_rgb)]
        prompt = self._template(self.processor, self.config, msgs, num_images=len(images))
        text = ""
        for r in stream_generate(self.model, self.processor, prompt, image=images,
                                 max_tokens=self.max_tokens, temperature=0.0,
                                 prompt_cache_state=self._pcs):
            text += r.text
        self._turns.append((images[-1], q, text.strip()))
        self._t_prev = self.t_now
        return text

    def _ask(self, frame_rgb: np.ndarray, question: str) -> str:
        if self.stream:
            return self._ask_stream(frame_rgb, question)
        prompt = self._template(self.processor, self.config, question, num_images=1)
        if self.conf:
            return self._ask_conf(frame_rgb, prompt)
        out = self._generate(self.model, self.processor, prompt, image=[Image.fromarray(frame_rgb)],
                             max_tokens=self.max_tokens, temperature=0.0, verbose=False)
        return getattr(out, "text", out)

    def _ask_conf(self, frame_rgb: np.ndarray, prompt: str) -> str:
        """Greedy decoding as `_ask`, plus per line (Food / Action / Thing) the mean and minimum
        log-probability of the chosen tokens and the mean top-1 − top-2 margin [T69]."""
        import mlx.core as mx
        from mlx_vlm import stream_generate

        text, per = "", []  # per token: (line field, logprob, margin)
        for r in stream_generate(self.model, self.processor, prompt,
                                 image=[Image.fromarray(frame_rgb)], max_tokens=self.max_tokens,
                                 temperature=0.0):
            if r.token is None or r.logprobs is None:
                continue
            lp = r.logprobs.reshape(-1)
            top2 = mx.sort(lp)[-2:].tolist()
            line = (text.rsplit("\n", 1)[-1].split(":", 1)[0].strip().lower())
            text += r.text
            per.append((line, float(lp[r.token].item()), top2[1] - top2[0]))
        for f in ("food", "action", "thing"):
            xs = [(a, b) for line, a, b in per if line == f]
            if xs:
                self._conf[f"{f}_lp_mean"] = round(sum(a for a, _ in xs) / len(xs), 4)
                self._conf[f"{f}_lp_min"] = round(min(a for a, _ in xs), 4)
                self._conf[f"{f}_margin"] = round(sum(b for _, b in xs) / len(xs), 4)
        return text

    def info(self):
        return {"checkpoint": self.spec["checkpoint"], "precision": self.spec.get("precision")}


class OpenRouterVision(_VLM):
    """
    Hosted inference through OpenRouter, for result quality only: latency includes the
    network and the provider's hardware, so it is never reported as K2 latency. Frames of
    non-public datasets are never sent (bench checks config/datasets.yaml `public`).
    """

    concurrency = 4

    def __init__(self, spec: dict, device: str):
        super().__init__(spec, device)
        self.key = os.environ.get("OPENROUTER_API_KEY")
        if not self.key:
            raise ModelNotAvailable("OPENROUTER_API_KEY not set (k2/.env or k1/.env)")
        self.providers: dict[str, int] = {}
        self.failed = 0

    def _ask(self, frame_rgb: np.ndarray, question: str) -> str:
        import time

        import requests

        buf = io.BytesIO()
        Image.fromarray(frame_rgb).save(buf, format="JPEG", quality=90)
        url = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
        body = {"model": self.spec["checkpoint"]["model"], "temperature": 0,
                "max_tokens": self.max_tokens,
                "messages": [{"role": "user", "content": [
                    {"type": "image_url", "image_url": {"url": url}},
                    {"type": "text", "text": question}]}]}
        if "reasoning" in self.spec["checkpoint"]:
            body["reasoning"] = self.spec["checkpoint"]["reasoning"]
        last_err = ""
        for attempt in range(10):
            try:
                r = requests.post("https://openrouter.ai/api/v1/chat/completions",
                                  headers={"Authorization": f"Bearer {self.key}"}, json=body,
                                  timeout=120)
            except requests.RequestException as e:
                last_err = str(e)
                time.sleep(min(60, 2 ** attempt))
                continue
            if r.status_code in (429, 500, 502, 503, 504):
                last_err = f"HTTP {r.status_code}"
                wait = r.headers.get("Retry-After")
                time.sleep(float(wait) if wait and wait.replace(".", "").isdigit()
                           else min(60, 2 ** attempt))
                continue
            r.raise_for_status()
            data = r.json()
            prov = data.get("provider", "?")
            self.providers[prov] = self.providers.get(prov, 0) + 1
            return data["choices"][0]["message"].get("content") or ""
        # Still failing after ~5 min: record the call as failed, keep the run going.
        self.failed += 1
        return f"[call failed: {last_err}]"

    def info(self):
        return {"checkpoint": self.spec["checkpoint"], "providers": self.providers,
                "failed_calls": self.failed,
                "note": "hosted inference: quality only, latency not comparable"}
