# PIC notes

Source document: [`Documents/PIC submitted_fenix.pdf`](../Documents/PIC%20submitted_fenix.pdf)

These notes are a structured transcription of the PIC2 research plan by **Gil Cruz Arroteia (112466)**, *Proactive Cooking Assistance via Dual-Tier Retrieval-Augmented Generation on Egocentric XR Video* (Instituto Superior Técnico, Universidade de Lisboa). Advisors: Augusto Esteves, Atabak Dehban.

They exist so people and coding agents can work from the plan without reopening the PDF.

## How to use this folder

| If you need… | Read |
| --- | --- |
| A one-page briefing before writing code | [`00-agent-briefing.md`](00-agent-briefing.md) |
| Problem, RQs, objectives, contributions | [`01-overview.md`](01-overview.md) |
| Definitions of RAG, K1/K2, streaming, proactivity | [`02-background.md`](02-background.md) |
| Literature gaps and hypotheses H1–H3 | [`03-related-work.md`](03-related-work.md) |
| Module-by-module system spec | [`04-architecture.md`](04-architecture.md) |
| User-study design, metrics, procedure | [`05-evaluation.md`](05-evaluation.md) |
| Timeline (Sep 2026 – May 2027) | [`06-schedule.md`](06-schedule.md) |
| Cited papers with links | [`07-bibliography.md`](07-bibliography.md) |
| K1 pipeline design spec (agents, ontology, module contracts) | [`08-k1-pipeline.md`](08-k1-pipeline.md) |
| K1 evaluation protocol (gold set, metrics, bias controls) | [`09-k1-evaluation.md`](09-k1-evaluation.md) |
| What counts as a recipe variation (thesis-ready definition, inventory, goal state) | [`10-recipe-variation.md`](10-recipe-variation.md) |
| K2 plan: model jobs, hardware, datasets, benchmark steps (current phase) | [`11-k2-plan.md`](11-k2-plan.md) |
| K2 evaluation protocol (labeller, gate, runtime; splits, bias controls) | [`12-k2-evaluation.md`](12-k2-evaluation.md) |
| K2 model candidates by pipeline slot, how each runs in real time, hardware filter | [`13-k2-model-candidates.md`](13-k2-model-candidates.md) |
| K2 evaluation dataset: why CaptainCook4D (thesis text) | [`14-k2-dataset-choice.md`](14-k2-dataset-choice.md) |
| K2 is evaluated on understanding, not steps (thesis text, with literature) | [`15-k2-understanding.md`](15-k2-understanding.md) |
| K2 next: real-time precedents; experiments that fix architecture and hardware | [`16-k2-next-experiments.md`](16-k2-next-experiments.md) |
| K2 design: what works, what does not, why (living) | [`17-k2-design-findings.md`](17-k2-design-findings.md) |
| K2 against published benchmarks: do they agree? (living) | [`18-k2-external-benchmarks.md`](18-k2-external-benchmarks.md) |
| **K2 design v1: what K2 is now, decided vs open (living spec)** | [`19-k2-design.md`](19-k2-design.md) |
| K2: anchoring things in 3D space (possibility, routes, next steps) | [`20-k2-spatial-anchoring.md`](20-k2-spatial-anchoring.md) |
| K2: true notes first (precision / F1, false-positive filters), known item lists, online re-ID | [`21-k2-precision-and-identity.md`](21-k2-precision-and-identity.md) |
| Fusion (K1 + K2): literature, design, offline plan FU1–FU8 | [`22-fusion-research.md`](22-fusion-research.md) |
| Deployment in theory: the system the results support, budget, what it can alert on, study options | [`23-deployment.md`](23-deployment.md) |
| Evaluation protocol (proposed 2026-11-25): K2 recipe-free, scored against onsets; Fusion ablation; statistics; datasets | [`24-evaluation-protocol.md`](24-evaluation-protocol.md), research in [`research-2026-11-25/`](research-2026-11-25/) |
| XR devices for the user test and splitting computation between device and computer (research 2026-11-27) | [`25-xr-devices-user-test.md`](25-xr-devices-user-test.md) |
| Notation and terms | [`glossary.md`](glossary.md) |

**Coding agents should start with `00-agent-briefing.md`, then `04-architecture.md`.** Do not invent a dialogue interface, a cloud-every-frame topology, or a multi-recipe scope. Those are out of spec.

## Project in one sentence

Build an XR cooking assistant that watches egocentric video, fuses a static recipe graph (`K1`) with a live object-state buffer (`K2`), and **intervenes without being asked**.

## Status of this corpus

- These files describe the **plan** (PIC), not a finished implementation in this repository.
- Sibling work on recipe-graph construction lives in [`../../../Cooking-Advisor`](../../../Cooking-Advisor) (blog scraping, LLM step extraction, Neo4j/Cypher graph synthesis for scrambled eggs). That is relevant to `K1`, not to capture, gating, `K2`, fusion, or the user study.
