# K2 model candidates

Written 2026-10-25, revised the same day. Goal: list every model, or type of model, worth
testing for K2, say how each runs in real time, and use the results to choose the hardware,
including the headset. Model facts were checked on the web on 2026-10-25. *check* marks a fact
not confirmed from a primary source. VRAM figures are estimates from parameter counts
(bf16 ≈ 2 bytes/param, 4-bit ≈ 0.6 bytes/param, plus activations). The smoke test (end of
this note) replaces them with measurements.

Plan: [`11-k2-plan.md`](11-k2-plan.md). Evaluation: [`12-k2-evaluation.md`](12-k2-evaluation.md).

## Scope of the test

Everything on this list is tested, in tier order. The tiers set the **order**, not what is
left out. The list is meant to grow: a new model is added as a row (and later an entry in
`k2/config/models.yaml`) and goes through the same smoke test and benchmark.

### Minimum set (what the PIC commits to)

This set alone answers the thesis question (cheap embedding matching vs a small VLM). Run it
first and finish it before anything else. Every other row in this note is an **extra**: run
it only if time allows or the minimum set leaves a gap the thesis must explain.

| Slot | Model | Why it is in the minimum |
|---|---|---|
| G | SSIM + ViT depth score | PIC gate |
| L | DART (pan / egg / butter / hand) | Crop, plus hand boxes for occlusion; one model for two jobs |
| A | B0 baselines + colour / gloss / texture floor | Floor every model must beat |
| A | CLIP ViT-L/14 zero-shot, and CLIP ⊕ DINOv2 + probe | PIC labeller |
| A | SigLIP 2 zero-shot + probe | One current encoder, so the thesis is not only on 2021 models |
| A | VidOSC | The state-change specialist; closest published model to the task |
| B | Gemma 4 E4B, 4-bit and bf16 | PIC VLM, both precisions |
| C | One Gemini model, offline | Ceiling |

Step recognition in the minimum uses zero-shot action prompts on the same CLIP / SigLIP 2 /
Gemma models, so it adds no model.

Nine families are covered:

1. **Vision encoders** (CLIP-style, self-supervised, video encoders): embed a frame, compare.
2. **Localisers** (open-vocabulary detectors and segmenters): find the egg, pan, butter.
3. **Decision models** ("System One"; Jev and similar): answer a typed question (choice, yes/no,
   score, box) with probabilities, no generated text.
4. **Multimodal LLMs** (VLMs): generate text from images or video.
5. **Streaming video LLMs**: one model watching the stream and deciding when to speak.
6. **Object-state-change specialists**: models trained for "initial → transitioning → end
   state" in video.
7. **Step / action recognition**: which recipe action the cook is doing.
8. **Hand–object models**: whether hands hide the pan.
9. **Non-learned baselines**: colour and texture measures any model must beat.

Plus the models used in each paper the PIC cites, and the current state of the art for
egocentric proactive assistance.

## Hardware

| Machine | Role |
|---|---|
| **IST box**: Core Ultra 9 285K, **RTX 5090 32 GB**, 64 GB DDR5-4800, 2 TB NVMe + 2 TB HDD | All reported numbers. Blackwell (sm_120): needs CUDA ≥ 12.8 and PyTorch / TensorRT / vLLM / llama.cpp builds for it |
| Mac (development) | Code, small runs. Never reported |
| Headset | **Not chosen.** Decided by these experiments (next section) |

Own recordings: egocentric scrambled-egg cooks recorded on Ray-Ban Meta glasses (on-device
recording, not live-streamed). They are used offline as a dataset.

### Hardware class of each model

Every candidate gets a **class**: the smallest hardware it could plausibly run on in real
time. The experiments then show which class is good enough, which in turn decides the headset
and whether a server is needed.

| Class | Hardware | Rough model limit |
|---|---|---|
| **H** headset / phone | Mobile NPU or GPU (XR headset SoC, phone) | ≤ ~1B params, int8/4-bit, a few ms per op |
| **E** edge | Jetson-class module or laptop GPU, 8–16 GB | ≤ ~4B at 4-bit |
| **S** server | The 5090 (32 GB) | ≤ ~30B at 4-bit, or several smaller models together |
| **X** cloud only | Hosted API | Not deployable under the PIC; ceiling or offline judge only |

Every model is **measured on the 5090**; the class is an estimate of where else it could run.
If an H-class model is good enough, a standalone headset is possible; if only S-class models
are, the PIC's headset + local server topology holds.

## Slots in the pipeline

| Slot | Job | Budget (from `12`) |
|---|---|---|
| **G** Gate | Drop redundant frames, keep event onsets | ≪ 10 ms |
| **L** Localiser | Find the egg / pan / butter (box or mask) so the labeller looks at the right region | ~20–40 ms |
| **A** State labeller (Job A) | Label each entity's state on every gated frame | ≤ 50 ms p95 |
| **B** VLM (Job B) | Propose step at startup; labeller on rare frames; Fusion's two sentences | ≤ 2 s p95 |
| **P** Step recognition | Which action class (`k1/config/variation_points.yaml`) is happening; feeds step completion and K2 clearing | ≤ 50 ms per update |
| **O** Occlusion | Hands over the pan → K2 writes `unknown` instead of a wrong label | ≤ 10 ms |
| **S** Streaming video LLM | A + B in one model over the stream (baseline) | real time at ~8 fps |
| **C** Ceiling | Best possible labels, offline only | none |

PIC configuration: G = SSIM + ViT depth score, L = none, A = CLIP + DINOv2, B = Gemma 4 E4B.

## How inference runs, by pattern

Each candidate below names its pattern.

1. **Per-frame embedding match (zero-shot).** Startup: the text encoder embeds one prompt per
   label ("a pan of runny raw beaten egg", …) or the propose step's descriptions; cached. Per
   gated frame: resize/crop → image encoder (one forward pass) → cosine similarity to each
   label embedding → softmax → `(label, confidence)`. Cost = one image-encoder pass.
2. **Per-frame features + trained head.** Same frozen forward pass; a linear probe or small MLP
   trained on dev maps the feature to a label. Optional small temporal head (GRU / 1-D conv
   over the last *n* features) for motion. Cost ≈ pattern 1.
3. **Clip encoder.** Ring buffer of the last *n* frames (e.g. 16 at 8 fps = 2 s); every *k*
   frames one forward pass over the clip → feature → probe. Sees change over time, adds up to
   the clip length in delay.
4. **Detect, then label.** Per frame: open-vocabulary detector with cached text prompts ("egg in
   pan", "pan", "butter") → box/mask → crop → pattern 1, 2 or 7 on the crop. Tracking keeps
   `entity_id` stable across frames.
5. **VLM prompt.** Image (or a few frames) → vision encoder → *N* visual tokens + prompt listing
   the candidate labels → prefill → decode a short answer. Latency ≈ prefill (grows with
   visual tokens) + decode (grows with output length). Constrained decoding to the label set
   keeps output to a few tokens.
6. **Streaming video LLM.** Frames encoded as they arrive into a bounded KV cache (attention
   sinks + recent window); at each step the model decides to stay silent or speak. Hard to bound
   latency per frame and hard to keep K1 and K2 apart, so a **baseline** only.
7. **Decision query.** Startup: the questions are fixed ("Which state is the egg in?" Choice of
   `liquid | coagulating | solid | scorched | not visible`; "Is the pan on the heat?" yes/no).
   Per gated frame: image + questions → one forward pass of an encoder or decoder trunk → a
   decision head returns a probability per option. **No text is generated**, so cost is about
   one prefill, and the output is already a K2 record: `(entity, label, probability)`. Several
   questions share one pass. The same pattern can serve Fusion (is this a conflict? which
   `D_t`?) from text.
8. **Online segmentation.** Per-frame features (from any encoder above) go into a causal model
   that keeps a hidden state (GRU / causal transformer) and outputs the current action class at
   every frame, using past frames only. Offline segmenters that look at future frames are only
   an upper bound.

## Candidates

Tier 1 = test first. Tier 2 = next. Tier 3 = test last or read only if time runs out.

### G — Gate

| Candidate | Pattern | What it does | Est. cost | Class | Tier | From |
|---|---|---|---|---|---|---|
| SSIM on downscaled grey frames (τ = 0.9 in YETI) | — | Drop frames too similar to the last one | < 2 ms CPU | H | 1 | YETI [8] |
| ViT `[CLS]` similarity + depth score `d_i` (window 8, threshold μ + 0.7σ in StreamRAG) | 1 | Event boundary at local maxima of `d_i` | 3–5 ms GPU, free if the labeller's features are reused | H | 1 | StreamRAG [1] |
| Em-Garde jump trigger (θ = 0.04) | 1 | Fire when any proposal's similarity rises by > θ between steps | free | H | 1 | Em-Garde [25] |
| SigLIP frame-to-frame similarity | 1 | EC-RAG's "visual sentinel" | 5–10 ms | E | 2 | EC-RAG [18] |
| Object-count change (PaliGemma-3B, "The number of objects in this image is") | 5 | YETI's second signal: intervene where the count changes | ~100+ ms | E | 3 | YETI [8] |
| Optical-flow magnitude (RAFT-small, or video-codec motion vectors) | — | Motion gate | 1–5 ms | H | 2 | — |
| **Settle gate** (k2 addition) | — | First steady frame after head movement, if the view differs from the last forwarded one; combined with the depth score + 3 s heartbeat it is the dev operating point (`04` §4.4 revision) | < 2 ms CPU | H | **1** | — |

### L — Localiser (not in the PIC)

SPOC [15] shows egg state changes are spatially uneven, and an egocentric frame shows hands,
hob and counter. Cropping to the pan is likely the largest single accuracy gain for patterns
1, 2 and 7.

| Candidate | Pattern | What it does | Est. cost on 5090 | VRAM | Class | Tier | Notes |
|---|---|---|---|---|---|---|---|
| **DART** ([mkturkcan/DART](https://github.com/mkturkcan/DART)) | 4 | SAM 3 as a real-time multi-class open-vocabulary detector, training-free. TensorRT FP16 backbone and encoder-decoder; text embeddings cached; frames pipelined across CUDA streams; optional ByteTrack IDs and masks | 15.8 fps (4 classes, 1008 px) on an RTX 4080; > 30 fps at 644 px; ~30 fps with the RepViT-M2.3 student | ~3–6 GB | S (E with small students) | **1** | Try state words as classes ("burnt egg") too: a labeller and a localiser in one. License: *check* |
| SAM 3 / SAM 3.1 | 4 | Text-prompted detection, segmentation and tracking with memory | SAM 3.1 ~32 fps on an H100 | ~4–8 GB | S | 2 | DART packages the same model faster |
| EfficientSAM3 / SAM3-LiteText | 4 | Distilled SAM 3 | faster than ViT-H | ~1–2 GB | E / H | 2 | For the headset class |
| GroundingDINO + SAM 2 + DeAOT | 4 | SPOC's pseudo-labelling chain: detect, segment, track | ~100+ ms | ~4 GB | S | 3 | Offline annotation helper more than runtime |
| OWLv2 | 4 | Open-vocabulary detector (Minerva-Ego hints) | 20–50 ms | ~1 GB | E | 2 | |
| YOLO-World / YOLOE | 4 | Open-vocabulary YOLO | 2–5 ms | < 1 GB | H | 2 | Version and license: *check* |
| Fixed crop | — | Lower bound; fails when the head moves | 0 | 0 | H | B0 | |

### A — State labeller: vision encoders

| Candidate | Pattern | Why | Est. ms / frame | VRAM | Class | Tier | From |
|---|---|---|---|---|---|---|---|
| **CLIP ViT-L/14** and **ViT-B/32** | 1, 2 | PIC choice; SPOC uses B/32 for mask-level state features | 3–10 | ≤ 1 GB | H (B/32) / E | **1** | PIC, SPOC [15] |
| **SigLIP 2** (So400m, 384 px) and SigLIP-SO400M | 1, 2 | Stronger zero-shot than CLIP; SO400M is the frame encoder of ProAssist and EC-RAG | 8–15 | ~1–2 GB | E | **1** | ProAssist [26], EC-RAG [18] |
| **DINOv2 ViT-L/14** (and S/B) | 2 | PIC choice; SPOC's global frame features. No text side, probe only | 3–10 | ≤ 1 GB | H (S) / E | **1** | PIC, SPOC [15] |
| **DINOv3** (distilled ViT-S to ViT-H+) | 2 | DINOv2's successor; the 7B teacher is too big per frame | 3–20 | ≤ 2 GB | H–E | **1** | — |
| **Perception Encoder** PE-Core B, L, G | 1, 2, 3 | Meta's CLIP-style encoder, the one inside SAM 3 | L 8–15; G 30–60 | 1–4 GB | E / S | **1** (L), 2 (B, G) | — |
| CLIP ⊕ DINOv2 + probe | 2 | The PIC / SPOC pairing as one feature | sum | ~2 GB | E | **1** | PIC, SPOC |
| **Qwen3-VL-Embedding-2B** (and 8B) | 1 | Em-Garde-style matcher: VLM-based embedder, image or video in | 30–80 per 2-s clip | ~5 GB (2B) | S | **1** (2B), 2 (8B) | Em-Garde pattern |
| Ops-MM-embedding-v1-2B | 1 | The exact Em-Garde matcher (2-s segments at 2 fps) | as above | ~5 GB | S | 2 | Em-Garde [25] |
| **V-JEPA 2 / 2.1** (ViT-L, ViT-g) + attentive probe | 3 | Video encoder; strong frozen-probe results on EPIC-KITCHENS-100 | 40–150 per 16-frame clip | 2–4 GB | S | 2 | — |
| Temporal head on any encoder above | 2 | 1–2 s of motion at almost no cost | +< 1 | ~0 | H | 2 | — |
| EgoVLPv2, LaViLa | 1, 3 | Egocentric video-language pretraining on Ego4D (2022–23) | 20–60 | 1–2 GB | E | 3 | — |

### A / B — Decision models ("System One")

New since the PIC. A decision model returns probabilities over fixed answers instead of text,
which is exactly the K2 record format and makes the confidence directly usable by Fusion.
Hosted ones are class X (offline only); open ones can be deployed.

| Candidate | Inputs | Open? | Reported speed | Class | Tier | Notes |
|---|---|---|---|---|---|---|
| **Liquid AI d1-3B** | Text + **image** | Open weights (license *check*) | 8 ms per question on an RTX 4090 (vendor) | E / S | **1** | From LFM2.5-VL-3B. Released 2026-10-07. A direct Job A candidate |
| **Liquid AI d1-omni-600M** | Text + image (also audio, not used) | Open weights (license *check*) | not published | H | **1** | Headset-class decision model on frames |
| **Jev 1.14** (TypeSafe, via OpenRouter Decisions API) | Text + image (from 1.14); Box primitive | Hosted only | P50 ~0.21 s (OpenRouter, text) | X | **1** as ceiling | Already used in K1 (`jev-1.13` critic gate). Image input and Box are early features |
| ScaleDown CDMs (Classify-1) ("Constrained Decoding Models", launched 2026-10-13) | Text + image | Hosted only (*check*) | vendor claims only | X | 2 | Request-compatible with the Decisions API, so it plugs into the same client as Jev |
| OpenAI Decisions API (GPT-6 Luna, constrained) | Text + image | Hosted, limited preview | 150 ms (vendor slide) | X | 3 | Schema and pricing not published |
| Decider-0.8B (Mapika), gutsy-0.8b, Kev 0.8B / 4B / 9B, openjev 4B | Text (images not stated) | Open (Apache-2.0 / MIT) | tens of ms | H / E | 2 for **Fusion**, not perception | Qwen3.5 fine-tunes. Useful for Fusion's conflict / `D_t` decision from text; not for frames unless image input is confirmed |
| Laya (421M, ModernBERT) | Text | Open, Apache-2.0 | 33 ms on a T4 | H | 3 | Same, for Fusion |

*open-alternative-jev* (a decision layer over any open LLM) is a way to turn any VLM below into
pattern 7; worth trying on Gemma 4 E4B and Qwen3.5-4B.

### B — Multimodal LLMs (Job B)

> Author's hand review of the tested VLMs (rankings, notes, author vs metrics):
> [`../k2/AUTHOR_REVIEW.md`](../k2/AUTHOR_REVIEW.md).

All run with pattern 5 on gated frames (or pattern 7 via a decision layer). Each tested at
4-bit and bf16. One serving stack for all (vLLM / SGLang preferred; llama.cpp for GGUF), so
latency compares models, not stacks.

| Candidate | Size | VRAM bf16 / 4-bit | Class | Tier | From / why |
|---|---|---|---|---|---|
| **Gemma 4 E4B** | 4.5B effective (8B with embeddings) | ~16 / ~5 GB | E / S | **1** | PIC choice. Apache 2.0, 2026-04-02. Frames at 1 fps, ≤ 60 s; 70–1120 visual tokens per image (sweep it) |
| **Gemma 4 E2B** | 2.3B effective (5.1B) | ~10 / ~3 GB | E | **1** | Half the cost: does E4B earn its latency? |
| **Qwen3.5** 0.8B, 2B, 4B, 9B | dense, natively multimodal | 4B ~9 / ~3 GB; 9B ~19 / ~6 GB | H (0.8B) – S | **1** (2B, 4B), 2 (0.8B, 9B) | Apache 2.0, March 2026 |
| **Qwen3-VL** 2B, 4B, 8B | dense | 8B ~17 / ~6 GB | E / S | **1** (8B), 2 | Backbone in EC-RAG; best small open model in LifeEval; Minerva-Ego's open model |
| **MiniCPM-V 4.5** (8B) and **MiniCPM-o 4.5** (9B, streaming full-duplex, audio) | dense | ~17–19 / ~6 GB | S | **1** | PIC [2]; MiniCPM-o 4.5 is EgoVoice's base (2026), which beats ProAssist on its own benchmark. Newer: MiniCPM-V 4.6 and 4.7 (1B; 35B-A3B), not on OpenRouter or MLX as of 2026-10-25 |
| **InternVL3.5** 1B, 2B, 4B, 8B (+ Flash) | dense | 2–17 GB | H – S | 2 (**1** for 8B) | EC-RAG backbone; evaluated in LifeEval |
| **Molmo2** (8B) | dense | ~17 / ~6 GB | S | 2 | CVPR 2026; open weights and data; can point at objects |
| VideoLLaMA3-7B | dense | ~15 / ~5 GB | S | 2 | EC-RAG backbone; LifeEval |
| LLaVA-OneVision-1.5-8B, LLaVA-Video-7B, InternVideo2.5-Chat-8B, LongVA-7B, mPLUG-Owl3-2B / 7B | dense | 4–17 GB | E / S | 3 | Evaluated in LifeEval |
| Qwen2-VL-7B, LLaVA-Video-7B, InternVL2.5-8B | dense | ~15 GB | S | 3 | StreamRAG's base models (older) |
| Qwen2.5-VL-7B | dense | ~16 / ~5 GB | S | 2 | Em-Garde's proposal parser base |
| PaliGemma-3B-mix-448 | dense | ~6 GB | E | 3 | YETI's counting model |
| SmolVLM2 (256M–2.2B), Moondream (latest) | tiny | < 5 GB | H | 2 | Headset-class VLMs. Current versions: *check* |
| **Open ceiling on the 5090 alone**: Qwen3.6-27B (Apache 2.0, April 2026), Qwen3-VL-30B-A3B, Gemma 4 26B-A4B, all 4-bit | 27–31B | ~16–20 GB at 4-bit | S (alone) | 2 | Best open model that fits the 5090: shows what a bigger server would buy |
| LLaMA-3.1-8B + SigLIP-SO400M (ProAssist model) | 8B | ~17 GB | S | 3 | ProAssist [26]; trained for when-to-talk at 2 fps |

### S — Streaming video LLMs (baseline only)

| Candidate | What it reports | Class | Tier | From |
|---|---|---|---|---|
| **ProAssist** (LLaMA-3.1-8B + SigLIP-SO400M) | Decides at each frame (2 fps) to stay silent or speak; trained on Ego4D, EPIC-KITCHENS, HoloAssist, Assembly101, EgoPER, WTaG. Code: pro-assist.github.io | S | **1** | PIC [26] |
| **Em-Garde** full system | Qwen2.5-VL-7B parser + 2B embedder matcher + MLLM responder; 10–15 fps on A100 | S | **1** | PIC [25] |
| VideoLLM-EyeWO (NeurIPS 2025) | Proactive egocentric: silent / respond / ask for higher-resolution frames; OVO-Bench online | S | 2 | — |
| MiniCPM-o 4.5 / EgoVoice | Streaming full-duplex; proactive spoken assistance (Oct 2026) | S | 2 | — |
| StreamingVLM | Bounded KV cache; up to 8 fps on an H100 | S | 2 | — |
| ThinkStream (ECCV 2026), Streamo, VideoLLM-online, ViSpeak | Streaming narration / when-to-respond | S | 3 | ViSpeak is StreamRAG's baseline |

### N — Egocentric narrators (K2 observer; added 2026-11-11)

K2's job is to say what is happening and remember when (`15`). Narrators trained on egocentric
video do that in text, with far smaller models than a VLM.

| Candidate | What it does | Class | Tier | From |
|---|---|---|---|---|
| **LaViLa narrator** (TimeSformer + GPT-2) | Time-stamped narrations of the camera wearer's actions ("C cracks the egg"), trained on Ego4D | E | **1** for E09 | [T23] |

### A — Object-state-change specialists

Trained for the exact task (an object going from an initial to an end state in video), unlike
the general encoders above.

| Candidate | Pattern | What it does | Code / weights | Class | Tier | Notes |
|---|---|---|---|---|---|---|
| **VidOSC** (Xue et al., CVPR 2024) | 3 | Labels each frame as background / initial / transitioning / end state for open-world objects; trained on pseudo-labels mined from narrations (HowToChange: 20 state changes, 134 objects); 60.7 % P@1 known, 58.2 % novel objects | [facebookresearch/VidOSC](https://github.com/facebookresearch/VidOSC): code, features, pseudo-labels, checkpoints | E / S | **1** | initial / transitioning / end maps onto liquid / coagulating / solid. HowToChange covers **frying** (egg among the objects), **melting** (butter), **whipping** (egg) and **browning**, close to our coagulation, butter and `scorched` changes. No scrambling and no liquid → solid transition, so test zero-shot first, then fine-tune on dev |
| Look for the Change (Souček et al., CVPR 2022) and its multi-task follow-up | 3 | Learns object states and the state-changing action together from untrimmed web videos (ChangeIt); reported zero-shot on EPIC-KITCHENS and Ego4D | [soCzech/LookForTheChange](https://github.com/soCzech/LookForTheChange); follow-up [soCzech/MultiTaskObjectStates](https://github.com/soCzech/MultiTaskObjectStates) (MIT) | E | 2 | Older; a second specialist to compare with VidOSC |
| SPOC (Mandikal et al., WACV 2026) [15] | 4 + 2 | Mask-level actionable / transformed labels with CLIP + DINOv2 | No code or weights released | S | 3 | Reimplement only if VidOSC and the general encoders fall short |
| OSCA baseline (2026, Ego4D) | 3 | Anticipates the next state change from visual context and a text history of actions and states | not checked | S | read only | Anticipation, not labelling. Not tested unless lead time (`12`, Q1) needs it |

### P — Step / action recognition

*2026-10-25:* K2 does not use K1 (`04-architecture.md` §4.5). The "K1-constrained decoding" row was
removed: forcing K2's action sequence to follow K1's order would hide the order deviations
Fusion must catch. Action recognition is done in the model's own words; Fusion aligns it.

The cheapest options reuse the labeller's models with action prompts; specialists come after.

| Candidate | Pattern | What it does | Code | Class | Tier | Notes |
|---|---|---|---|---|---|---|
| **Zero-shot action prompts** on the Tier-1 encoders, decision models and VLMs | 1, 5, 7 | One prompt or Choice option per action class ("cracking an egg into a bowl", …) | — | H–S | **1** | No extra model; tests how far the labeller's models go |
| **Frozen V-JEPA 2.1 / PE-Core video + probe** on the action classes | 3 | Video features with a small head trained on dev | facebookresearch/vjepa2, perception_models | S | **1** | V-JEPA 2.1 + probe heads is the 2026 EPIC-KITCHENS-100 challenge recipe |
| **Online segmentation head** (GRU / causal transformer) on Tier-1 frame features | 8 | Causal per-frame action label | Write it in `k2/` | H–E | **1** | The streaming version of temporal action segmentation |
| ProTAS (CVPR 2024) | 8 | Progress-aware online action segmentation for egocentric procedural tasks | [Yuhan-Shen/ProTAS](https://github.com/Yuhan-Shen/ProTAS), no license file | E | 2 | Shows offline-trained segmenters degrade when run online |
| MiniROAD (ICCV 2023) | 8 | Lightweight RNN online action detection | [jbistanbul/MiniROAD](https://github.com/jbistanbul/MiniROAD), no license file | H | 2 | |
| LaViLa / AVION | 2, 3 | Egocentric video-language models trained on Ego4D narrations, fine-tuned on EPIC-KITCHENS-100 | [facebookresearch/LaViLa](https://github.com/facebookresearch/LaViLa), [zhaoyue-zephyrus/AVION](https://github.com/zhaoyue-zephyrus/AVION), both MIT | S | 2 | Verbs such as crack, stir, pour are in EPIC |
| InternVideo2 | 3 | Large video foundation model, strong on EPIC | [OpenGVLab/InternVideo](https://github.com/OpenGVLab/InternVideo), Apache-2.0, maintained (2026) | S | 2 | |
| ASFormer, LTContext, DiffAct | offline | Offline temporal action segmentation (use future frames) | public | S | 3 | Upper bound only |
| Hierarchical streaming VLM (Kang et al., ICCV 2025) | 6 | Online action localisation on Ego4D-GoalStep with a VLM | *check* | S | 3 | |

### O — Hands and occlusion

| Candidate | Pattern | What it does | Code | Class | Tier | Notes |
|---|---|---|---|---|---|---|
| **MediaPipe Hands** | — | Real-time hand landmarks on mobile; hand box over the pan box → occluded | public | **H** | **1** | Cheapest occlusion check |
| **"hand" as a localiser class** in DART / YOLO-World | 4 | Hand boxes from the localiser already running | as above | — | **1** | No extra model |
| 100DOH hand-object detector (Shan et al., CVPR 2020) | 4 | Hands, contact state, touched object | public | E | 2 | Contact state also helps step recognition |
| EgoHOS (ECCV 2022) | 4 | Segments hands and the objects they interact with in egocentric video | public | S | 2 | |
| Real-time egocentric HOI system (Finocchiaro et al., 2025) | 4 | YOLO-World fine-tuned for hands and objects + Mamba action recogniser, 30 fps | Code announced: *check* | E | 3 | |

### Non-learned baselines (floor for every model)

| Baseline | What it measures | Signal for | Class |
|---|---|---|---|
| Browning index on the pan crop (mean CIELAB a*, b* and L*, share of dark-brown pixels) | Colour shift to brown or dark | `scorched` | H |
| Specular share (share of saturated highlight pixels) | Liquid egg is glossy; set egg is matte | `liquid` vs `solid` | H |
| Texture energy (edge density, local variance) | Curds raise texture | `coagulating` | H |
| Pan–hob box overlap from the localiser | Pan on the heat source | `pan_on_heat` | H |

These need a pan crop (slot L) and a few thresholds fixed on dev. If a model does not beat
them, the model is not earning its cost.

### Not for this phase

- **Procedural mistake detection** (EgoPER, Action Effect Modeling (ICLR 2026), zero-shot VLM
  mistake detection on EgoPER / CaptainCook4D): deciding that a step is wrong is Fusion's job.
  Kept for the Fusion note.
- **Audio** (sizzle and frying sounds; PE-AV, CLAP, AST / BEATs, YAMNet): **out of scope**, author decision 2026-10-25. The PIC does not name it, and it adds a second input to annotate, sync and evaluate. Only video frames are used, also for models that accept audio.
- **Text-to-speech** for `D_t = 2` alerts: notification stage.
- **3D hand mesh** (HaMeR, WiLoR): more than K2 needs.

### C — Ceiling (offline, not deployable)

A current Gemini model, per frame or per clip (the leader in LifeEval and Minerva-Ego), and
Jev 1.14 with image input. Own column in every table.

## Models used in the papers the PIC cites

| Ref | Paper | Models it uses | What we take | Note |
|---|---|---|---|---|
| [1] | StreamRAG | ViT `[CLS]` similarity + depth score (window 8, τ = 0.7) for event segmentation; base video LLMs Qwen2-VL-7B / 72B, with LLaVA-Video-7B and InternVL2.5-8B compared; ViSpeak, VideoRAG, StreamChat as baselines | Gate formula and its settings | The ViT for the depth score is not named in the paper: choose one (DINOv2-S or the labeller's encoder) |
| [2] | MiniCPM-V 4.5 | The model itself (8B) | B, Tier 1 | |
| [6] | LifeEval | 26 MLLMs. Best: Gemini 2.5 Pro (MCQ), GPT-5 (open-ended). Best small open: Qwen3-VL-8B (thinking) | Qwen3-VL-8B as the open reference; the rest Tier 3 | Query-triggered benchmark |
| [7] | Minerva-Ego | Gemini 2.5 Pro / Flash, GPT-4.1, GPT-5, Claude Sonnet 4, Qwen3-VL; OWLv2 for object hints; SAM 2 tracks | OWLv2 as localiser; "highlight the object" hints as a prompt trick for B | Benchmark at google-deepmind/neptune |
| [8] | YETI | SSIM (τ = 0.9) + PaliGemma-3B object-count change, 1 fps, on HoloAssist | SSIM gate; PaliGemma Tier 3 | No hardware or latency reported |
| [9] | Sensible Agent | GPT-4o (context, queries, responses), YAMNet audio, OpenAI TTS, on Android XR (Project Moohan, WebXR) | Nothing for K2; relevant to notification delivery | Cloud models only |
| [10] | Tracking the Truth (STEMO) | Not stated in the abstract | — | **Withdrawn (v2, 2026-08-15)** for errors in its evaluation. Do not rely on its results; the PIC cites it for object-centric trajectories |
| [15] | SPOC | CLIP ViT-B/32 (local mask features, pseudo-labels), DINOv2 (global features), GroundingDINO + SAM + DeAOT (masks, tracking); datasets HowToChange, WhereToChange, VOST (out of distribution) | CLIP + DINOv2 pairing; localiser chain; VOST role | No code or speed given |
| [18] | EC-RAG | SigLIP visual sentinel; Qwen3-VL-8B, VideoLLaMA3-7B, InternVL3.5-8B backbones; Qwen3-Embedding-4B; ChromaDB + Neo4j; **single RTX 5090 32 GB**, memory plateaus at ~17.6 GB; dynamic events at 8 fps, static at 2 fps | Same GPU as ours: a reference for memory; SigLIP sentinel; the 8 / 2 fps split | |
| [25] | Em-Garde | Qwen2.5-VL-7B proposal parser (SFT + GRPO); **Ops-MM-embedding-v1-2B** matcher (not CLIP), 2-s segments at 2 fps; jump trigger θ = 0.04; ~13 fps on A100 | Propose–match pattern; embedder matcher; trigger | The PIC's CLIP + DINOv2 matcher comes from SPOC, not Em-Garde |
| [26] | ProAssist | LLaMA-3.1-8B-Instruct + SigLIP-SO400M, 2 fps; LLaMA-3.1-70B to generate dialogues; LLaMA-Guard-3-8B to filter | Streaming baseline; its datasets | Code at pro-assist.github.io |

[17], [32] and [35] are memory and scoring papers with text-only models; they do not add
perception candidates.

## Filter by hardware (5090, full system loaded at once)

| Configuration | Est. VRAM | Fits 32 GB? |
|---|---|---|
| DART (~5) + SigLIP 2 (~2) + Gemma 4 E4B bf16 (~16) + KV (~2) | ~25 GB | Yes |
| DART + d1-3B (~7) + Gemma 4 E4B bf16 | ~30 GB | Tight; Gemma at 4-bit |
| DART + labeller + Qwen3.5-9B bf16 (~19) | ~28 GB | Tight; use 4-bit |
| Any 8B VLM bf16 + V-JEPA 2 ViT-g + DART | > 30 GB | 4-bit VLM only |
| Open ceiling (27–31B, 4-bit) | 16–20 GB alone | Alone only; not part of the full system |

Compute is the likelier limit: at 8 fps a frame has 125 ms. Each model is timed alone, then
with Gemma generating at the same time (contention, Q3).

## Next steps

1. **Smoke test on the 5090.** One 60-second egocentric clip; every Tier-1 model alone and with
   Gemma 4 E4B generating. Record ms/frame p50 / p95, fps, peak VRAM. Out: one table that
   replaces the estimates above.
2. **Model registry** `k2/config/models.yaml`: id, slot, pattern, class, checkpoint and revision
   hash, license, precision, serving stack. New models are added here.
3. **Real-time walkthrough per model.** For each Tier-1 model, a recorded run (frames in,
   per-stage timings, labels out) rendered as a timeline, to show how its inference runs.
4. Then the public datasets and the own Ray-Ban recordings
   ([`12-k2-evaluation.md`](12-k2-evaluation.md), Data and splits).

## Open points

- **"CDM that Harvard launched":** not found. The nearest match is ScaleDown's Constrained
  Decoding Models (2026-10-13), listed above; no Harvard link was found. Confirm the name or
  link.
- Licenses of DART, SAM 3 / 3.1 weights, Liquid d1. Current versions of SmolVLM, Moondream,
  YOLOE. Whether the open decision models accept images.
- ProTAS and MiniROAD have code but no license file: fine to run for research; ask the
  authors before redistributing anything derived from them.
- Tracking the Truth [10] is withdrawn: decide how the thesis cites it.
