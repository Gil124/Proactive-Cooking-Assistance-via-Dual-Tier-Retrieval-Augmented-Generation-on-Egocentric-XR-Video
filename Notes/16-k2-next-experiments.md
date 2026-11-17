# 16 — K2: real-time precedents and the experiments that fix architecture and hardware

Written 2026-11-11, after E00–E04 and the decision that K2 is evaluated on understanding
(`15`). Goal: the smallest set of experiments after which (a) the K2 architecture is defined
and (b) the hardware it needs is known. References `[n]` = PIC, `[Tn]` = added after the PIC
(`07`).

## 1. Real-time precedents: how working systems do it

| System | Use case | Architecture | Reported speed / hardware |
|---|---|---|---|
| StreamMind [T11] | Streaming video dialogue, proactive | Constant-cost perception per frame (state-space feature extractor) + a **cognition gate** that invokes the LLM only on relevant events | 100 fps on one A100 (authors' claim) |
| VideoLLM-online [T12] | Streaming narration / assistance on Ego4D | LLM decides at every frame whether to speak | 10–15 fps on A100, 5–10 fps on RTX 3090 (7B) |
| ProVideLLM [T13] | Real-time procedural video understanding (steps, mistakes) | Memory = **verbalised text tokens** for the long term + visual tokens for the short term, interleaved | 10 fps per-frame, 25 fps dialogue, ~2 GB GPU memory (arXiv abstract; GPU and model size to check in the paper) |
| Em-Garde [25] | Proactive streaming understanding | Propose once (heavy), match continuously (light embedder) | 10–15 fps on one A100 (PIC) |
| YETI [8] | Proactive AR interventions | 1 fps SSIM gate before any model | gate cost negligible |
| Vinci / Vinci2 [T14, T15] | Real-time / proactive egocentric assistant on glasses, GoPro, phone | Device streams to a backend serving the model; Vinci2 keeps three memories (temporal summaries, knowledge graph, visual embeddings) | Vinci2: not reported |
| Egocentric Co-Pilot [T16] | Assistive smart-glasses agent | Glasses stream over WebRTC to cloud or on-premise inference | on-glasses inference judged too slow (per search summary; to check in the paper) |
| CookAR [T17] | Kitchen-tool affordances in AR for low-vision users (10 participants) | Quest 2 + ZED Mini stream to a laptop GPU (RTX 4080 mobile) that runs the segmentation model | 46.8 ms per frame (~21 fps): streaming 16.8 + recognition 16.0 + return 10.4 + rendering 3.4 ms; users still noticed errors and latency |

What they share, and what it means for K2:

1. **Two speeds.** A cheap module runs on every frame; the expensive model runs only on
   events. That is the PIC's design (gate → labeller → VLM at key moments). No system runs a
   VLM on every frame in real time; the fastest ones gate it.
2. **Heavy models run off the device.** No shipping or research glasses run a VLM fully
   on-device in real time; systems stream to a phone, an on-premise server or the cloud. The
   PIC's hybrid topology (§4.11) matches this.
3. **Memory as text plus a short visual window.** ProVideLLM's verbalised long-term memory and
   Vinci2's summaries + graph match K2's SES records in text; recent frames stay as features.
4. **Gated real-time VLM systems report throughput on datacentre GPUs** (A100). CookAR shows a
   kitchen AR loop on a consumer laptop GPU, with the network as a third of its latency, but
   for tool segmentation, not food state. None reports a food-state tracker on a consumer GPU
   with a closed-loop budget: the 5090 measurements are a contribution, not a replication.

## 2. Experiments, in order

Each defines one architectural or hardware decision. Quality runs use the Mac / OpenRouter
(dev only); runtime runs use the 5090 only (`12` Q3).

### Defines the architecture (can start now)

| Exp | Question | Decides | Needs | Cost |
|---|---|---|---|---|
| **E06** | VLM called at the gate's key moments (+ slower heartbeat) vs on a 4 s clock | How the VLM is scheduled; calls per minute (feeds the hardware load) | Shortlist (Qwen3.5 4B / 2B, Gemma 4 E4B) | Mac, ~1 day |
| **E08** | What K2 stores: free description vs structured "object – state – action" record vs encoder track + VLM at boundaries; and the segmentation rule | K2 record format and when a record is written | Memory-question and error-event layers (`15`), built from CaptainCook4D gold | Re-scoring + one prompt variant run, ~1 day |
| **E09** | Two speeds vs one, scored on understanding: encoder track on every gated frame + VLM at events, vs VLM alone, vs encoder alone | Whether a fast per-frame module is needed in K2 at all | Understanding layers (no egg gold) | ~1 day |
| *(moved)* | *Egg-state timeline (macro-F1, transition-time error)* | *Fusion's rules, not K2 (author, 2026-11-11)* | *Egg-state gold* | *Fusion phase* |

### Defines the hardware (5090)

| Exp | Question | Decides | Cost |
|---|---|---|---|
| **H1** Per-model profile | `12` Q3 per model: p50 / p95 latency, VRAM, 4-bit vs full precision, image-token count sweep, serving engine (vLLM / llama.cpp / TensorRT) | Which model + precision + engine meets the targets (labeller ≤ 50 ms, VLM ≤ 2 s p95) | ~1 day |
| **H2** Real-time replay of the whole K2 | Dev videos streamed at capture rate (8 fps, wall clock) through gate → labeller → VLM → memory, with Fusion's Gemma call (Job B) competing. Measure: lag from frame to K2 record (p50 / p95), queue growth over a 15-min cook, sustained fps, peak VRAM, GPU utilisation | Whether the architecture is real time on the 5090, with what headroom | ~1 day |
| **H3** Minimum hardware | Rerun H2 with the 5090 constrained to emulate smaller classes: power / clock caps; VRAM budgets of 8, 12, 16, 24 GB (models that fit); CPU-only gate. Plus the Mac M4 16 GB as an "edge laptop" class point | The **minimum spec table**: per architecture variant, the smallest class that keeps p95 lag under budget | ~1–2 days |
| **H4** Transport | Round-trip of a frame packet from the headset's position to the 5090 (same LAN, VPN), phone as headset proxy; frame size vs JPEG quality vs labeller accuracy | Network term of the latency budget; whether the gate must run on the device to save bandwidth | half a day |
| **H5** Device-side gate | Gate (SSIM + settle on CPU, DINOv2-small depth score) on a phone-class CPU / NPU | Whether the gate can run on the headset (PIC §4.11 edge layer) | half a day |

H2 also reports TeleEgo's Real-Time Accuracy (understanding answers that are correct *and* available within a decision window) and Memory Persistence Time [T22].

H2's budget: the PIC requires end-to-end delay "well below the seconds-scale window of a
cooking state transition" (§4). Proposed K2 target (author to confirm before H2): frame → K2
record p95 ≤ 2 s at event frames, no queue growth over a 15-min cook.

### Validates on the real setting

| Exp | Question | Needs |
|---|---|---|
| **E11** Own recordings | Chosen architecture on the author's Ray-Ban scrambled-egg videos (local models only): does the settle gate hold for glasses head motion; quality on the target task | Own recordings |
| **E12** Test split, once | Frozen choices (gate, schedule, record format, models) on CaptainCook4D test | All of the above frozen |

## 3. Dependencies

```
now ──► E06 ──► E08 ───────────────┐
                                   ├─► H2 ─► H3 ─► minimum spec table
5090 ─► H1 ───────────────────────┘     H4, H5 (parallel)
E08 ─► E09 ─► (model choice) ─► H2 rerun with final models
                                              └─► E11 ─► E12
```

E06 and E08 fix the architecture shape (when the VLM runs, what K2 stores), so the load H2
must carry is known. H1 can start as soon as the 5090 is reachable, independently. H3's table
is the hardware answer; it is rerun once E10 fixes the models.

## 4. Indicative numbers so far (Mac / OpenRouter, not K2 latency)

Mac M4 16 GB, per call: CLIP ViT-L/14 141 ms p50 (249 ms p95), DINOv2-L 86 ms, SigLIP 2 240 ms;
MLX 4-bit VLMs: Gemma 4 E2B 1.0 s, Qwen3.5 2B 1.0 s, Qwen3.5 4B 1.6 s, Gemma 4 E4B 3.8 s p50.
At the E03 gate (87 % of 4 fps frames dropped, about 0.5 forwards per second), a VLM called on
every forward would be asked about every 2 s: a 4B 4-bit model at ~1.6 s per call would keep
up on a laptop-class GPU at ~80 % busy, with no room for Fusion's call. This
suggests the 5090 has large headroom and that H3 may find a much smaller sufficient class.
This is a hypothesis for H2 / H3, not a result.
