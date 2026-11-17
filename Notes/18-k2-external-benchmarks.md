# 18 — K2 against published benchmarks (living note)

Started 2026-11-12 at the author's request: refer to outside benchmarks and say whether they
agree with ours. K2's goal is the best model for **real-time awareness in a kitchen** (author,
2026-11-12), not the best model for egg recipes. Our benchmark is CaptainCook4D (`14`) scored
by the understanding questions (`15`, `k2/EXPERIMENTS.md` E08), with change delay and the
author's review (`k2/AUTHOR_REVIEW.md`) beside it. Papers are `[Tn]` in `07-bibliography.md`.
Update this note whenever an experiment adds a model that a paper also tested.

## What exists

No published benchmark tests small VLMs describing a kitchen live from a head camera, and none
scores VLMs on CaptainCook4D. The closest ones each cover part of K2's task:

| Benchmark | Kitchen | Live | Closest K2 part | Our models or relatives tested |
|---|---|---|---|---|
| VSAS-Bench [T54] | Partly, not egocentric | Yes, with latency | Model size under real-time limits | Qwen3-VL 2B / 4B / 8B |
| Ego-MC-Bench [T55] | Yes, egocentric, eggs | Yes | Noticing events as they happen (mistakes) | Qwen3.5 0.8B / 2B / 9B, Qwen3-VL 2B / 8B, Gemini 3 Flash |
| EgoStream [T56] | Partly (HD-EPIC) | Yes | Memory questions | Qwen3-VL 8B |
| ProactEgoMem [T57] | Partly | Yes | What changed and where it is | Qwen3.5 9B, Gemma 4 31B, Gemini 2.5 Flash |
| HD-EPIC VQA [T58] | Yes | No | Fine-grained action, ingredient, object motion | Qwen2.5-VL 7B / 32B, Gemini Pro |
| BARISTA [T59] | Coffee making | No | Activity, hand-object (what is in use) | Qwen3.5 9B, Gemma 4 31B, Gemini 3 Flash |

Not tested anywhere: Qwen3.5 4B (our observer), Gemma 4 E2B / E4B, SmolVLM2, LFM2.5-VL,
MiniCPM-V 4.7, Ministral 3, Gemini 3.8 Flash. For these, our results are the only evidence.

## Do they agree with ours?

Ours: `devall01` (all models on the same 4 s clock, one pass, dev split) unless noted. Our
noise rule: a difference under about 5 points overall is a tie. "Agree" means the same order,
or a tie on our side where the paper's gap is also small.

| Pair | Outside | Ours | Verdict |
|---|---|---|---|
| Gemini Flash vs Qwen3-VL 8B | Ego-MC zero-shot 32.7 vs 30.7 (Flash slightly ahead) | 41 % vs 40 % | **Agree** (both close) |
| Gemini Flash vs Qwen3.5 9B | BARISTA activity 0.765 vs 0.716; Ego-MC 32.7 vs 6.1; ProactEgoMem (2.5 Flash) state 28.8 vs 17.7 | 41 % vs 33 % | **Agree** (Flash ahead) |
| Qwen3-VL 8B vs Qwen3.5 2B | Ego-MC zero-shot 30.7 vs 0.0 | 40 % vs 25 % (clock); 2B 38 % under the gate (`dev06b`) | **Agree** on the clock; under the gate the gap closes |
| Qwen3.5 9B vs Qwen3.5 2B | Ego-MC 6.1 vs 0.0 | 33 % vs 25 % | **Agree** (bigger ahead) |
| Qwen3.5 9B vs Gemma 4 31B | ProactEgoMem: Gemma ahead (state 34.2 vs 17.7); BARISTA: Qwen ahead on activity (0.716 vs 0.684), Gemma ahead on hand-object | 33 % vs 28 % (tie) | **Mixed** outside too; no conflict |
| Bigger is not always better | VSAS-Bench async: Qwen3-VL 4B 46.8 > 8B 44.3; EgoAdapt: inference recipe matters more than capacity | Qwen3.6 27B 30 %, Gemma 4 31B 28 % below Qwen3.5 4B 37 % | **Agree** |
| Live memory is slow | EgoStream: every in-cache memory policy below real time (1–5.5 s / frame) | K2 keeps memory as text and calls the VLM once per event or 4 s | **Agree**; supports K2's text-log design |
| Tracking is the weak part | ProactEgoMem: state 18 % and location 22 % for Qwen3.5 9B vs capture 54 % | Free entity tracking hurt the 4B (`dev08f`); E21 planned | **Agree** |
| Qwen3-VL 4B vs 8B vs 2B | VSAS-Bench sync 51.6 / 54.3 / 42.4, async 46.8 / 44.3 / 38.0 | E23 (3 review videos, gate): 4B 40 %, 2B 41 %; 8B 40 % on the clock (all dev) | **Partly**: the 8B gives no gain over the 4B (agree with async), but our 2B is not behind (VSAS: −9 points); and neither Qwen3-VL beats Qwen3.5 4B (44 % on the same videos) |

Reading: where a paper and we test the same pair, the order agrees in every case so far. The
ranking our benchmark produces is consistent with the outside evidence; the absolute numbers are
not comparable (different tasks and scoring). This answers part of the worry that CaptainCook4D
ranks models wrongly. It does not answer the other part, that its recipe-step questions
under-rate how good the notes are (`k2/AUTHOR_REVIEW.md` §4); that is E20's job.

Caveats: most pairs are only two models; the outside numbers come from different tasks
(mistakes, coffee, memory) and different versions (Gemini 2.5 / 3 Flash vs our 3.8); several
of our gaps are one pass and inside the noise rule.

## Possible next step (not queued)

Run K2 itself on a small outside set, so both benchmarks score the same model on the same
pipeline: a few HD-EPIC videos (CC BY 4.0; public, so API models are allowed) with its
fine-grained action, ingredient and object-motion questions answered from K2's memory, as E08
does. This adds a second dataset, against the one-dataset decision (`14`), so it waits for the
author.

## Change log

- 2026-11-12: created from [T54]–[T59]; nine comparisons, eight agree or tie, one pending.
