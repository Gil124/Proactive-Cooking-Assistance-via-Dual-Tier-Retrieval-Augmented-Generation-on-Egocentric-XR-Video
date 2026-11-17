# K2 evaluation dataset: choice and rationale

Decided 2026-10-25. Written as thesis text (methodology chapter, "Datasets"). Facts were
checked against the dataset paper and its released annotations on that date.

The perception models of K2 are evaluated on **one public dataset, CaptainCook4D** [Peddi
et al., NeurIPS 2024 Datasets and Benchmarks], used for the whole thesis, and on the
author's own egocentric recordings at the study station. Public and own results are reported
separately and never pooled.

## Requirements

The dataset has to let the same models be judged on the task the assistant performs during
the user study (`05-evaluation.md`): one person preparing scrambled eggs while wearing a head
camera. Five requirements follow.

| # | Requirement | Why |
|---|---|---|
| R1 | **Egocentric** video from a head-worn camera | The assistant sees the cook's view through an XR headset; third-person or web video changes what is visible (hands, pan, occlusion) |
| R2 | **Eggs cooked in a pan**, ideally scrambled | The state labeller must see egg go from liquid to set; any other food tests a different transition |
| R3 | **Timed step annotations** whose steps match the K1 action classes (crack, whisk, season, heat fat, eggs into pan, cook, plate) | Step recognition and gate onsets can then be scored without new annotation |
| R4 | **Recordings with mistakes**, especially heat and timing | The assistant intervenes on deviations; a dataset of only correct runs cannot show whether a model notices one |
| R5 | **Open licence and direct access** | One dataset for the whole thesis must be obtainable without delays and redistributable in results and figures |

No public dataset annotates egg *state* (liquid / coagulating / solid / scorched). This label
is therefore annotated by the author on whichever dataset is chosen, with the protocol in
`12-k2-evaluation.md`. The choice is about which dataset best meets R1–R5.

## Candidates considered

| Dataset | R1 egocentric | R2 eggs in a pan | R3 K1-like steps | R4 mistakes | R5 access | Outcome |
|---|---|---|---|---|---|---|
| **CaptainCook4D** (2024) | Yes, head-mounted GoPro Hero 11 (+ HoloLens 2) | Yes: *Scrambled Eggs* and *Herb Omelet with Fried Tomatoes*, 33 recordings | Yes: crack, whisk, add salt/pepper, heat oil, pour eggs into pan, stir until set, plate | Yes: planned and impromptu errors, including temperature and timing | Apache-2.0, direct download | **Chosen** |
| Ego-Exo4D (2024) | Yes, Aria glasses | Yes: scrambled eggs, omelette, tomato & eggs | Keysteps, partly | Proficiency, not errors | Signed licence, approval required | Not chosen: equivalent coverage, but a licence step and no mistake annotations |
| EPIC-KITCHENS-100 (2022) | Yes | Egg actions occur, but not as one recipe | Verb/noun actions, not recipe steps | No | Open, registration | Not chosen: no recipe structure to map to K1 |
| CMU-MMAC (2009) | Yes, 640×480 at 12 Hz | Yes, scrambled eggs | Partly; annotations known to be incomplete | No | Unclear | Not chosen: low resolution and incomplete labels |
| VOST (2023) | Yes (from Ego4D / EPIC) | Not specific | No: object masks under transformation, no state or step labels | No | Open | Not chosen: answers segmentation, not state or step |
| EgoPER (2024) | Yes | No egg recipe | Yes | Yes | Open | Not chosen: no eggs |
| HowToChange (2024) | No: web video | Frying, melting, whipping (eggs among objects) | State-change phases, not steps | No | Open | Used only to train VidOSC, not for evaluation |
| Breakfast Actions (2014) | No: third person | Scrambled and fried egg | Yes | No | Open | Not chosen: not egocentric |

## Decision

CaptainCook4D is the only candidate that meets all five requirements. Two of its 24 recipes
put eggs in a pan on a hob: *Scrambled Eggs* (16 recordings) and *Herb Omelet with Fried
Tomatoes* (17 recordings), 9.7 hours of egocentric video across 5 cooks and 8 kitchens. Their
steps map directly onto the K1 action classes (`k2/config/label_map.yaml`), and 21 of the 33
recordings contain annotated mistakes, among them cooking on high instead of medium heat
(recordings 16_27, 16_28) and cooking the eggs for half the stated time (16_26). It is
released under Apache-2.0 and downloadable without an application, so results, frames and
figures can appear in the thesis.

Ego-Exo4D was the closest alternative: it also contains scrambled eggs, filmed on glasses
closer in form to the study headset. It was not chosen because it needs a signed licence and
approval, does not annotate mistakes, and adds nothing CaptainCook4D lacks for this task. Using
one public dataset throughout keeps every model comparison on the same videos.

## The dataset as used

| Item | Value |
|---|---|
| Recipes | Scrambled Eggs (16), Herb Omelet with Fried Tomatoes (17) |
| Video | GoPro, head-mounted, 640×360 at 29.97 fps (the dataset's 360p release; 4K exists) |
| Cooks / kitchens | 5 cooks, 8 kitchens (of the dataset's 8 participants and 10 kitchens) |
| Duration | 9.7 h |
| Step labels | Dataset steps → K1 action classes; steps outside K1 (chopping onion, tomato, cilantro; adding milk) → `other` |
| Mistakes | 21 recordings with errors; relevant to K2: temperature (10) and timing (16) error annotations |
| Egg-state labels | Annotated by the author (`12-k2-evaluation.md`) |
| Split | By cook, fixed before any model was run: dev = cooks 3, 4, 6 (14 videos); test = cooks 1, 7 (19 videos) — `k2/config/splits.yaml` |

## Limitations

- **Not the study's recipe or kitchen.** The scrambled eggs are Indian-style (onion, tomato,
  chilli, turmeric) and the omelette is folded; K1's dish is plain scrambled eggs. The egg
  transitions are the same, but more of each video is spent on other ingredients, mapped to
  `other`.
- **Camera.** A head-mounted GoPro, not glasses; the field of view and mounting height differ
  from the study headset. The author's own recordings close this gap.
- **Few cooks.** Five cooks in the egg subset; results are reported with confidence intervals
  over videos (`12-k2-evaluation.md`, Statistics).
- **Little burning.** The mistakes include high heat and short cooking, but few, if any, burnt
  eggs. The `scorched` label is expected to come mostly from the author's recordings with
  deliberate errors.
- **Resolution.** The 360p release is used for development; 4K is available if small visual
  cues (browning, gloss) turn out to need it.

## Role of the author's recordings

The own recordings (Ray-Ban Meta glasses, the study station, plain scrambled eggs, deliberate
burning) are the second evaluation source. They provide what CaptainCook4D cannot: the study's
camera and kitchen, the K1 recipe, `scorched` examples, and the optimal intervention times
`t*`. Results on them are reported in their own column.

## References

- R. Peddi et al., "CaptainCook4D: A Dataset for Understanding Errors in Procedural
  Activities," NeurIPS 2024 Datasets and Benchmarks. https://arxiv.org/abs/2312.14556 —
  data and annotations: https://github.com/CaptainCook4D
- K. Grauman et al., "Ego-Exo4D," CVPR 2024. https://arxiv.org/abs/2311.18259
- D. Damen et al., "EPIC-KITCHENS-100," IJCV 2022.
- F. De la Torre et al., CMU-MMAC, CMU-RI-TR-08-22, 2008.
- VOST: https://www.vostdataset.org/
- Z. Xue et al., "Learning Object State Changes in Videos: An Open-World Perspective"
  (HowToChange), CVPR 2024.
