# K2 plan — live state buffer and perception

Agreed with the author on 2026-10-23, before K1 was closed (tag `k1-1.0`). This is the
starting point for K2 work. Architecture: [`04-architecture.md`](04-architecture.md) §4.5 and
§4.7. Briefing: [`00-agent-briefing.md`](00-agent-briefing.md).

## What K2 is (PIC)

A bounded, in-memory buffer of `(entity_id, state_label, confidence, t)` records, stored as
SES transitions `S_{t-1} --E_t--> S_t`, cleared when the matching recipe step is complete.
Filled by **propose–match** (Em-Garde):

- **Propose** (once, at startup): Gemma 4 E4B reads K1 and builds a library of visual
  proposals for the expected transitions.
- **Match** (every gated frame): CLIP + DINOv2 compare the frame with the library. The large
  model is not in the per-frame loop.

## What K1 hands over (`k1/data/k1/graph.final.json`, read with `k1_pipeline/query.py`)

- **Label set K2 must produce:** every `(entity, k2_label)` used in node conditions:
  `egg` (liquid, coagulating, solid), `butter` (solid, liquid), `oil`, `salt`, `pepper`,
  plus `scorched` for the safety bounds. Labels: `liquid | coagulating | solid | scorched`
  (frozen compile map in `k1/config/ontology.yaml`).
- **Visual proxies are needed for the safety bounds.** Bounds are temperatures (coagulation
  ≈62 °C, full ≈70 °C, Maillard browning). An RGB camera cannot measure them, so each bound
  needs a visual proxy (browning, curds pulling from the pan). Not yet specified.
- **Action classes** (`k1/config/variation_points.yaml`) are what K2 must recognise to tell
  which step the cook is on: crack, mix_eggs, season, fat_into_pan, heat_fat, pan_to_heat,
  eggs_into_pan, cook, remove_from_heat, finish_off_heat, plate.
- **Branch selection** needs more than egg state: butter melted or not, pan on the heat.
- **Physical order** (`K1Query.required_before`) is what may trigger an intervention;
  **preference points** (`K1Query.preferences`) never trigger one (Notes/10, A.3).

## Two model jobs — evaluate separately

| Job | Runs | Candidates | Budget |
|---|---|---|---|
| A. Streaming state labeller (writes K2) | Every gated frame (~8 fps before gating) | CLIP / SigLIP / DINOv2, zero-shot or with a small trained head | Tens of ms per frame |
| B. Vision-language model (propose step, Fusion's two sentences) | Startup, and on high conflict only | Gemma 4 E4B (PIC), plus Qwen-VL small, MiniCPM-V, InternVL, SmolVLM (check current versions) | ~1–2 s |

Thesis question: is cheap embedding matching good enough to label egg state, or does a small
vision-language model on gated frames do better within the latency budget? A proprietary
model (e.g. Gemini) may be run offline as a ceiling only; it is not deployable under the PIC.

## Hardware

IST machine, the PIC's "local GPU server": Intel Core Ultra 9 285K, **RTX 5090 (32 GB)**,
64 GB DDR5, 2 TB NVMe + 2 TB HDD.

- 32 GB fits Gemma 4 E4B unquantised alongside CLIP/SigLIP + DINOv2, so 4-bit vs full
  precision becomes a variable to test, not a necessity.
- Blackwell GPU: needs CUDA ≥ 12.8 and matching PyTorch / vLLM / llama.cpp builds. Pin the
  environment early (container or `uv` lock, as in `k1/`).
- Measure contention: does the labeller's frame rate drop while the VLM generates?
- Measure network round-trip from where the headset will actually be (same LAN vs VPN).
- The Mac is the development machine; report latencies from the 5090 only.

## Data

- **Own recordings** (author, in progress): egocentric scrambled-egg cooks at the lab station,
  including deliberate errors (high heat, burning). The only source of `scorched` and of `t*`.
- **Public datasets** for comparable numbers. Pick 2–3, request access first (Ego4D-derived
  sets need a signed licence):

| Dataset | Answers | Note |
|---|---|---|
| CaptainCook4D (Scrambled Eggs, Herb Omelet) | Step recognition, gate; labeller once annotated | **Downloaded** 2026-10-25 (33 videos, 360p). Apache-2.0 |

Revised 2026-10-25 ([`12-k2-evaluation.md`](12-k2-evaluation.md), Data and splits): VOST has
masks only, CMU-MMAC is low-resolution with incomplete annotations; both dropped. CaptainCook4D
is the **only public dataset for the whole thesis**; rationale in [`14-k2-dataset-choice.md`](14-k2-dataset-choice.md).

## Steps

1. **Evaluation spec** ([`12-k2-evaluation.md`](12-k2-evaluation.md), like `09` for K1; written 2026-10-25): Q1 labeller accuracy
   (macro-F1, transition-time error), Q2 gate (onset recall vs frames dropped), Q3 runtime
   (latency, throughput, VRAM, contention).
2. **Access and downloads** to the 5090 (HDD for storage, NVMe for working sets).
3. **One annotation format** for public and own videos (`entity_id, label, t_start, t_end,
   video_id`), one converter per dataset, a frozen `label_map.yaml` to the four labels plus
   `unknown`.
4. **Dev/test splits** fixed before any tuning. *CaptainCook4D done 2026-10-25*
   (`k2/config/splits.yaml`).
5. **Replay benchmark** (`k2/bench`, `uv` + CLI like `k1/`): decode ~8 fps → gate → labeller →
   gold → metrics + per-frame latency; models as plugins with one interface
   `label(frame, candidate_labels) -> (label, confidence, ms)`; log GPU, precision, versions.
   *Built 2026-10-25 (`k2/`, see `k2/README.md`)*, with overlay videos and a review app
   (`k2 review`) for the author's manual ratings.
6. **Baselines, cheapest first:** zero-shot CLIP/SigLIP → frozen features + linear probe →
   VLM per frame (4-bit and full precision) → gate threshold sweep.
7. **Freeze, run test, report** public and own-video results in separate columns.
8. **Then the K2 runtime:** bounded SES buffer and step-completion clearing, driven by the
   replay harness, so Fusion can be built before a headset is available.

Schedule (Gantt): K2 Sep W3 – Dec W2; Fusion Oct W3 – Jan W2. Data collection is the long pole.
