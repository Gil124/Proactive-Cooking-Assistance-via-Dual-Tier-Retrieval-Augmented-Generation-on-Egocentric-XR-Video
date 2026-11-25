# Egocentric datasets for the K2 architecture choice (research, 2026-11-25)

Scope: replace or complement CaptainCook4D (CC4D) for the K2 evaluation (recipe-free
"what is visibly happening" log) and for a Fusion evaluation (recipe knowledge). Nothing was
downloaded; sources are papers, project pages, READMEs and licence pages.

Marks: **[V]** = read in a source during this session (URL given). **[R]** = my recollection,
not re-checked. **[A]** = the author's own measurement in this repo.

Earlier choice (Notes/14-k2-dataset-choice.md) picked CC4D because of eggs + mistakes + Apache-2.0.
With eggs no longer required, the deciding factor becomes **how precise the action onsets are**
and **how close the camera is to the study headset**.

---

## 1. Comparison table

| Dataset | Ego device / res / fps | Hours, videos, people | Kitchen share | Recipe-free labels (verb+noun etc.) | Recipe steps | Mistakes | Boundary protocol (who) | Licence / access | Smallest usable download |
|---|---|---|---|---|---|---|---|---|---|
| **HD-EPIC** (CVPR 2025) | Project Aria glasses, 1408×1408 RGB, 30 fps [V] | 41.3 h, 156 videos (avg 15.9 min), 9 participants, 9 kitchens [V] | 100 % home kitchens [V] | 59,454 fine-grained actions (mean 2.0 s) with verb/noun classes, hands; 20K object movements (start/end of motion + boxes); 51K audio events; masks; gaze priming [V] | 69 recipes; step start/end given by participants, plus "prep" segments tied to each step (93.1 % of steps) [V] | Not annotated [V: none mentioned] | Self-narration → ≥3 AMT workers per narration mark start/end; best two by tIoU; merged if IoU>0.5; HIT min agreement 0.3, failed HITs redone or done manually; random QC [V] | **CC BY 4.0**, data.bris, open (no form) [V] | Per-participant folders on data.bris; total 2.3 TiB incl. everything [V]; video-only size per participant not stated. No low-res/features [V]; YouTube copies "viewing only" [V] |
| **EPIC-KITCHENS-100** (IJCV 2022) | Head-mounted GoPro (Hero7 for new part) [V]; 1920×1080 typical [V, video_info example]; 50 fps (new part) [V] | 100 h, 700 videos, 37 participants, 45 kitchens [V] | 100 % kitchens, unscripted [V] | 89,977 action segments, 97 verb / 300 noun classes [R for class counts]; VISOR masks + hand-object relations [V] | None | None | Pause-and-talk narration → AMT start/end starting from the narration time, 5 workers/segment (4 in EPIC-55), consensus [V]; EPIC-55 QC: 5.7 % of 300 sampled segments did not fully enclose the action [V] | **CC BY-NC 4.0**, open download, per-video script [V] | Per-video download supported [V]; official RGB frames at 256 px height [V]; 740 GB (extension) / 1.1 TB (original) zipped packages [V]; no official features in annotations repo [V] |
| **CaptainCook4D** (NeurIPS 2024 D&B) — current | GoPro 4K 30 fps head-mounted + HoloLens 2 (360p) [V]; 360p release used [repo] | 94.5 h, 384 recordings, 8 participants, 10 kitchens, 24 recipes [V] | 100 % cooking [V] | Fine-grained actions for ~20 % of data only (Whisper-based tool) [V] | 5.3K step annotations [V] | 7 categories (prep, measurement, technique, timing, temperature, missing, order) [V] | **Each video annotated by the person who recorded it** in Label Studio, checked by a second reviewer; no start definition, no agreement [V] | Apache-2.0, open [V] | 360p GoPro + pre-extracted features offered [V] |
| **Ego-Exo4D** keystep (CVPR 2024) | Aria 1408×1408, 30 fps [V] | 1,286 h total, 221 ego-h (v2) [V]; cooking: >650 takes, ~100 h ego [V] | cooking is one of 8 scenarios [V] | Atomic action descriptions: single timestamp, "roughly within a second", often 2 independent annotators [V] | 664–689 keysteps (start/end, essential/optional) [V] | Procedural mistakes only as a weakly supervised test target (no training labels) [V] | Keystep protocol in appendix, not read [—] | Licence via lab22.ai, ~2 days approval [V] | `downscaled_takes/448` = 438.6 GB (all), `features/omnivore_video` = 50 GB; filters `--benchmarks keystep --views ego` [V] |
| **Ego4D Goal-Step** (NeurIPS 2023 D&B) | Ego4D mix of devices [R] | 430 h of step segments (cooking portion), 48K segments; goals for 2,807 h [V] | Step set = cooking scenario only [V] | Ego4D narrations (single timestamps) [V] | 86 goals / 514 steps, hierarchical goal→step→substep [V] | No (essential/optional/irrelevant flags) [V] | Annotators review full-length videos, iterative taxonomy; ~2× video duration, ~10K worker-h [V]; no agreement number [V] | Ego4D licence via lab22.ai, ~48 h, AWS credentials 14 days [V] | Features ~220 GB, full videos ~7 TB [V]; 540p "video_540ss" exists [R] |
| **EgoPER** (CVPR 2024) | HoloLens 2, 1280×720, **15 fps** [V] | 28 h, 386 videos (213 normal / 173 error), 11 participants, 2 environments [V] | 5 cooking tasks (pinwheels, coffee, quesadilla, tea, oatmeal) [V] | Active-object + hand boxes on ≥3 frames/step, hand-contact state [V] | Step start/end, framewise [V] | Yes: omission, addition, modification, slip, correction (framewise) [V] | Not described beyond "we annotated" [V] | **Email request**, OneDrive link valid 2 weeks; licence not stated [V] | Per-task zips; I3D and VideoCLIP features provided [V] |
| **HoloAssist** (ICCV 2023) | HoloLens 2, 896×504, 29.5 fps [V] | 166 h, 2,221 sessions, 222 participants [V] | ~0 % cooking (coffee/espresso machines only) [V] | 1,887 fine-grained actions (49 verbs/165 nouns, 1–2 s) [V] | Coarse actions [V] | Correct/mistake per fine-grained action [V] | Not described; QC by self-review, audit, constraint checks [V] | CDLA-Permissive-2.0, direct download [V] | Width-256 compressed videos 144.6 GB [V] |
| **Assembly101** (CVPR 2022) | 4 egocentric **monochrome** views + 8 fixed RGB [V] | 4,321 videos [V]; ~513 h [R] | 0 % (toy assembly) | 1M fine-grained segments [V] | 100K coarse [V] | Mistake detection task [V] | — | CC BY-NC 4.0 [V] | Per-view download; TSM features [V] |
| **IndustReal** (WACV 2024) | HoloLens 2, 1280×720 [V] | 27 participants [V] | 0 % (toy-car assembly) | Action recognition, assembly states [V] | Procedure steps [V] | 38 error types [V] | — | main licence not found; extension Apache-2.0 [V] | — |
| **EgoProceL** (ECCV 2022) | Mixed (re-uses CMU-MMAC, EGTEA Gaze+, MECCANO, EPIC-Tents + new) [V] | 62 h, 16 tasks, 130 subjects [V] | CMU-MMAC + EGTEA cooking part | No | Key-steps [V] | No | Key-step lists by annotators [V] | Not found [—] | — |
| **EgoLife** (CVPR 2025) | Aria glasses [V] | 300 h (266 retained), 6 people, one week [V] | Daily life, some cooking [R] | Dense captions / narrations; EgoLifeQA 3K long-context Qs [V] | No | No | — | Not found [—] (HF lmms-lab) | — |
| Breakfast (contrast) | Third-person [V via Notes/14] | 77 h, 52 people, 10 recipes [R] | 100 % | No | Coarse steps | No | — | open | — |
| EGTEA Gaze+ / GTEA (contrast) | Head-mounted, 1280×960 24 fps [R] | ~28 h, 32 subjects, 7 recipes [R] | 100 % | 106 action classes, 10K instances [R] | Recipe | No | Rubicon re-annotation of GTEA Gaze+ exists [V] | open after form [R] | — |

---

## 2. Per-dataset notes

### HD-EPIC — https://hd-epic.github.io/ · paper https://arxiv.org/abs/2502.04144 (CVPR 2025) · data https://data.bris.ac.uk/data/dataset/3cqb5b81wk2dc2379fx1mrxh47 · annotations https://github.com/hd-epic/hd-epic-annotations
- **Device:** Project Aria glasses, RGB 1408×1408 at 30 fps, gaze 60 fps; 9 participants, 156 videos, 41.3 h, recorded over several days in their own kitchens. Converted to 30 fps MP4 with 48 kHz binaural audio [V, arXiv HTML]. Aria glasses are the closest form factor to the study's Ray-Ban Meta of any candidate except Ego-Exo4D/EgoLife.
- **Fine-grained actions:** participants narrate their own videos; transcripts checked by humans; **≥3 AMT workers per narration mark start and end**; the two best annotators by temporal IoU are merged when IoU>0.5, otherwise the top one is used; HITs below agreement 0.3 are redone with up to three new annotators, then annotated manually; random QC [V]. Off-camera actions could be skipped [V]. Mean action 2.0 s (±3.4 s) [V]. No overall agreement number is reported [V].
- **Narration columns:** `start_timestamp`, `end_timestamp`, `narration_timestamp`, `verbs`, `nouns`, `verb_classes`, `noun_classes`, `main_action_classes`, `hands` [V, GitHub].
- **Object movements:** start/end timestamps of each object's motion with boxes at onset and end; 20K movements; object–fixture associations manually verified [V]. Directly a "where did X go / when was it moved" ground truth for a memory.
- **Recipe steps:** participants gave step start/end times; the authors matched steps to actions. A separate **"prep"** segment (all actions that get ready for a step, e.g. chopping onion earlier) is attached to 93.1 % of steps; prep mean 54.5 s, step mean 78.2 s [V]. This is exactly the step-vs-preparation split that CC4D lacks. Ingredient add and weigh segments are annotated with start/end [V].
- **VQA benchmark:** 26.6K 5-way multiple-choice questions in 7 categories (recipe, ingredient, nutrition, fine-grained action, 3D perception, object motion, gaze); Gemini Pro 38.5 % [V]. Offline, not streaming [V by format: inputs + question + choices].
- **Mistakes:** none annotated [V: not mentioned anywhere read].
- **Licence:** data.bris lists **CC BY 4.0** (open data) [V] → frames can appear in a thesis with attribution. Participants signed consent and release forms [V].
- **Size:** whole archive 2.3 TiB; folders per participant (Videos/P01…P09) but no per-file sizes shown [V]. No low-res release or features [V]. Estimate [R/inference]: 41 h of 1408² video at typical Aria bitrates is a few hundred GB; 2–3 participants (~10–15 h) likely ~100 GB. Must downscale locally to e.g. 448² for the Mac.
- **Downstream:** Ego2World (arXiv 2605.13335) builds state-transition worlds from HD-EPIC narrations [V, search snippet].

### EPIC-KITCHENS-100 — https://epic-kitchens.github.io/ · paper https://arxiv.org/abs/2006.13256 · annotations https://github.com/epic-kitchens/epic-kitchens-100-annotations · downloader https://github.com/epic-kitchens/epic-kitchens-download-scripts
- Head-mounted GoPro (Hero7 for the extension), 50 fps, 37 participants, 45 kitchens, 700 videos, 100 h, unscripted [V]. Example resolution 1920×1080 in video_info [V].
- **Boundaries:** pause-and-talk narration; AMT workers start from the narration timestamp and mark bounds; 5 workers per segment in EPIC-100 (was 4), tutorial first; "resulted in higher agreements" but no number [V]. EPIC-55 protocol (same family): best-agreeing pair merged by union if IoU>0.5; constraints ≥0.5 s and cannot start before the previous action's start; QC of 300 random segments: **5.7 % boundary errors** (start/end not fully enclosing the action) [V, arXiv 1804.02748v2 §3.5].
- Columns: `narration_timestamp`, `start_timestamp`, `stop_timestamp`, `verb`, `noun`, `verb_class`, `all_nouns` … [V].
- Recipe-free only: no recipe steps, no mistakes. VISOR adds hand/active-object masks and hand–object relations [V].
- **Licence:** CC BY-NC 4.0 (annotations README) [V]; open download, per-participant or per-video [V]. Frames in a (non-commercial) thesis fine with attribution [inference].
- **Size:** extension 740 GB zipped, original 1.1 TB zipped (frames+flow) [V]; official RGB frames rescaled to 256 px height [V] — small enough for Mac VLMs. No official visual features in the annotations repo [V] (third-party TSN/TSM features exist [R]).
- **Online benchmarks:** online action detection on EK100 is commonly reported with mean top-5 recall (verb/noun/action) — TeSTra 39.7/45.6/25.1, MAT 44.5/48.3/26.3, MiniROAD 39.2/42.7/22.7 (as tabulated in arXiv 2406.01079) [V]; action anticipation 1 s before start, class-mean top-5 recall [V]; offline detection mAP@IoU 0.1–0.5 [V]; online temporal action localisation (DUGO, arXiv 2610.41402) [V].

### CaptainCook4D (current) — https://arxiv.org/abs/2312.14556 · https://captaincook4d.github.io/captain-cook/ · https://github.com/CaptainCook4D/annotations
- 384 recordings, 94.5 h, 8 participants, 10 kitchens, 24 WikiHow recipes; GoPro 4K 30 fps + HoloLens 2 [V].
- **Annotation protocol: each recording was annotated by the person who recorded it** (Label Studio), then checked by a second reviewer; no start definition, no agreement [V]. Fine-grained actions exist for only ~20 % (10K actions) [V].
- Errors: 7 categories, linked to steps with descriptions, classified by participants after recording [V].
- Licence Apache-2.0 [V]; 360p, 4K, HoloLens and pre-extracted features offered [V].
- **[A]** Author check: step starts median 9 s early (26 clips, 22/26 >3 s early); 44-clip check: median −9 s.
- Audits: see §4.

### Ego-Exo4D (keystep) — https://arxiv.org/abs/2311.18259 · https://docs.ego-exo4d-data.org/download/
- Aria 1408×1408 30 fps; 1,286 h total, 221 ego-h; cooking >650 takes, 170+ chefs, 60 environments, ~100 h ego [V].
- Keysteps: start/end, label, description, essential/optional, data-driven hierarchical taxonomy [V]; annotator protocol is in an appendix I did not read.
- Atomic action descriptions: one verb, one timestamp "roughly within a second", many videos with two independent annotator sets [V] — point labels, not intervals.
- Benchmarks: keystep recognition (top-1 on trimmed clips); **energy-efficient online keystep recognition** (per-frame mcAP + mW, causal) [V]; **procedure understanding** (causal; previous/optional/missing/next keysteps, mistakes; cAP; random ≈50 %) [V].
- Access: licence at lab22.ai (~2 days) [V]. `downscaled_takes/448` 438.6 GB, `features/omnivore_video` 50 GB, `--benchmarks keystep --views ego` filters [V]. Non-commercial status not verified.
- Repo note: earlier rejected for licence step and no mistake labels; still true.

### Ego4D Goal-Step — NeurIPS 2023 D&B, https://proceedings.nips.cc/paper_files/paper/2023/file/7a65606fa1a6849450550325832036e5-Paper-Datasets_and_Benchmarks.pdf · https://github.com/facebookresearch/ego4d-goalstep
- Step set = cooking portion of Ego4D: 48K step segments, 430 h, 86 goals/514 steps; goal→step→substep; essential/optional/irrelevant flags [V].
- Annotators watch full-length videos; iterative taxonomy; ~2× real time; ~10K worker-hours [V]. No agreement metric [V].
- Benchmarks: step localisation, **online goal/step detection** (per-frame mAP, LSTR setup), step grounding (Recall@1, IoU 0.3) [V].
- Access via Ego4D licence (lab22.ai, ~48 h, 14-day AWS credentials) [V]; features ~220 GB; full videos ~7 TB [V].
- Step-level, so the same "step ≠ action onset" issue as CC4D is likely; not checked.

### EgoPER — https://www.khoury.northeastern.edu/home/eelhami/egoper.htm · https://github.com/robert80203/EgoPER_official
- HoloLens 2, 1280×720, **15 fps**; 386 videos (213 normal, 173 with errors), 28 h, 11 participants, 2 environments; RGB, depth, audio, gaze, hands [V, CVPR 2024 PDF].
- Step start/end framewise incl. error steps; error types omission/addition/modification/slip/correction; active-object and hand boxes on ≥3 frames of every step; hand-contact state [V].
- Metrics: segment Error Detection Accuracy, framewise micro-AUC, omission accuracy/IoU, TAS metrics (Acc, IoU, Edit, F1@0.5) [V]. Offline (trained on normal videos).
- Access: email the authors; OneDrive link valid 2 weeks; licence not stated [V]. I3D and VideoCLIP features provided [V].
- Audit (PIE-V, §4): only 51 % "Error Validity" — many labelled errors are permissible variants [V].

### HoloAssist — https://arxiv.org/abs/2309.17024 · https://holoassist.github.io/
- HoloLens 2, 896×504 at 29.5 fps; 166 h, 2,221 sessions, 222 participants; 20 object-centric tasks (GoPro, Switch, Nespresso, printers, IKEA…) — **not cooking** [V].
- Fine-grained actions (1–2 s), per-action mistake label, instructor interventions [V]; no boundary protocol [V]; Pro2Assist paper says HoloAssist "does not mark boundaries between steps" [V].
- CDLA-Permissive-2.0, direct download; width-256 videos 144.6 GB [V]. Benchmarks: mistake detection (F), intervention type prediction, hand-pose forecasting, action recognition [V].

### Assembly101 / IndustReal / EgoProceL / EgoLife (brief)
- Assembly101: egocentric views are **monochrome** [V, download README] — unusable for food/state colour cues; CC BY-NC 4.0 [V].
- IndustReal: HoloLens 2 720p, toy-car assembly, 38 error types, procedure step recognition [V]; licence of main set not found.
- EgoProceL: 62 h aggregate of existing datasets + PC assembly; key-step lists only [V].
- EgoLife: 300 h Aria daily life (6 people, a week), captions every 30 s, EgoLifeQA (long-context, 66 % need >2 h look-back) [V]; licence not found. Interesting for a long-horizon memory, not for onset precision.

---

## 3. Streaming / online benchmarks found (metrics)

| Benchmark | Data | Task | Metric | Source |
|---|---|---|---|---|
| EK100 online action detection | EPIC-100 | per-frame verb/noun/action | mean top-5 recall [V] | arXiv 2406.01079 |
| EK100 anticipation | EPIC-100 | predict action 1 s ahead | class-mean top-5 recall [V] | arXiv 2006.13256 |
| Online goal/step detection | Ego4D Goal-Step | per-frame step class | per-frame mAP [V] | Goal-Step paper |
| Energy-efficient keystep | Ego-Exo4D | causal per-frame keystep | mcAP + mW [V] | arXiv 2311.18259 |
| Procedure understanding | Ego-Exo4D | missing/next/mistake keysteps, causal | cAP [V] | arXiv 2311.18259 |
| Qualcomm Interactive Cooking / LiveMamba | CaptainCook4D | live instruction + mistake feedback | Instruction Completion Acc. within a **30 s window** "to account for annotation noise"; mistake P/R/F1 same window [V] | arXiv 2511.21998 |
| ProAssist | Ego4D Goal-Step, EPIC, HoloAssist, Assembly101… | proactive dialogue from stream | [R: timing-aware F1 + LLM judge] | arXiv 2506.05904 (EMNLP 2025) |
| ESTP-Bench | egocentric | proactive streaming QA answerable only in future windows | ESTP-F1 [V] | arXiv 2510.14560 |
| Pro2Bench / EgoProactive | Ego4D, Ego-Exo4D, EPIC, HowTo100M, HoloAssist + 31.4 h new | when to interrupt + guidance | Turn Macro-F1, Procedure Macro, PQS [V] | arXiv 2606.04970 |
| EgoServe (Vinci2) | continuous egocentric | proactive service, 4 horizons | [not read] | arXiv 2607.11523 |
| ODAS (action start) | THUMOS/ActivityNet (not ego) | online detection of action start | point-level AP (p-AP) with offset tolerance [R] | Shou et al. ECCV 2018 |

No online action-*start* benchmark on an egocentric kitchen dataset was found. The closest
usable construction is p-AP-style scoring on HD-EPIC or EPIC-100 start_timestamps.

---

## 4. Audits of annotation quality (temporal boundaries / label noise)

1. **Moltisanti, Wray, Mayol-Cuevas, Damen, "Trespassing the Boundaries", ICCV 2017** —
   https://arxiv.org/abs/1703.09026 · https://dimadamen.github.io/Trespass — found inconsistent
   start/end bounds within and across annotators and datasets on three public egocentric
   datasets; up to 10 % accuracy drop as bounds are shifted; proposes **Rubicon Boundaries**
   (start = when the goal-directed action begins, after the preparation phase); +4 % accuracy
   when using them; Rubicon labels released for GTEA Gaze+ [V]. *This is the theoretical
   anchor for the author's CC4D finding: CC4D step starts sit at the "pre-Rubicon" preparation.*
2. **EPIC-KITCHENS-55 §3.5** (arXiv 1804.02748): 5.7 % of 300 sampled segments with boundary
   errors; boundary constraints and two-annotator merge rule [V].
3. **Kim, Moltisanti, Mac Aodha, Sevilla-Lara, BMVC 2022** (arXiv 2210.04933): multi-verb
   re-annotation of part of the EPIC-100 validation set; "significant levels of label noise and
   overlap" [V]; a search snippet says discarded videos included bad temporal boundaries and
   out-of-view actions [not verified in the PDF].
4. **Plizzari et al., ARGO1M, ICCV 2023** (arXiv 2306.08713, App. A.2): manual start times on a
   "small subset" of Ego4D vs narration timestamps: mean offset 0.6 s (start), 0.9 s (end) [V].
   EgoVLP (arXiv 2206.01670) calls Ego4D narrations single timestamps [V].
5. **Loginova & Keller, PIE-V, arXiv 2604.15134 (CVPRW 2026 tag)**: audits 25 mistake videos
   each from EgoPER, EgoOops, CaptainCook4D, Assembly101 on 9 rubric metrics (CC4D Error Validity
   74 %, EgoPER 51 %); appendix: CC4D steps sharing nearly the same segment with different IDs
   (recording 2_28: "Cut 1/8 garlic clove" 564.6–624.6 s vs "Mince…" 582–640 s) and object
   inconsistencies (1_33), "a substantial amount of noise for the models" [V]. Does not measure
   onset offsets.
6. **Qualcomm, arXiv 2511.21998**: removed "some noisy mistake annotations" from CC4D, added
   their own mistake timestamps, and use a 30 s tolerance window "to account for annotation
   noise" [V].
7. CC4D paper itself: steps annotated by the recording participant [V] — a plausible cause of
   early starts (the cook knows when they "began" the step, including fetching items).

No paper was found that measures CC4D step-onset offsets against visible action onsets; the
author's [A] measurement (median −9 s) appears to be new.

---

## 5. Recommendation

### (a) Recipe-free K2 evaluation (what is visibly happening, onsets, object moves)
1. **HD-EPIC** — best fit. Aria glasses (closest to the study headset), dense action intervals
   (mean 2 s) with multi-annotator agreement filtering, separate **object-movement start/end**
   labels, verb/noun classes, gaze, CC BY 4.0 open download, and an offline fine-grained-action /
   object-motion VQA set usable as "memory questions". Dev subset: 2–3 participants (~10–15 h),
   downscaled locally to 448² or 360p. Cost: large native files, no low-res release.
2. **EPIC-KITCHENS-100** — fallback / second dataset. Most-studied boundaries (5.7 % error on
   EPIC-55 QC), per-video download, official 256-px frames (ideal for 16 GB Mac), but GoPro
   (like CC4D), CC BY-NC, no recipes, and boundaries are single-annotator-pair AMT.
3. Ego4D Goal-Step / Ego-Exo4D atomic descriptions — only if licence is already signed; point
   timestamps (±~1 s) are good for "did the log mention X around t", worse for intervals.

### (b) Fusion (recipe-knowledge) evaluation
1. **HD-EPIC recipe steps + prep** — 69 recipes with step and prep intervals linked to actions:
   lets Fusion be scored on "step onset excluding prep" — directly avoids the CC4D problem. No
   mistakes, so omission/error alerts cannot be scored here.
2. **CaptainCook4D (keep)** for mistakes/omissions only, with a tolerance window (Qualcomm uses
   30 s) or the author's onset re-annotation; it remains the only open (Apache-2.0) cooking set
   with planned errors incl. timing/temperature.
3. **EgoPER** as mistake contrast (cooking, framewise error labels, 720p but 15 fps, email
   access, licence unclear, half its errors judged permissible by PIE-V).
4. Ego-Exo4D keystep (cooking ~100 h ego, 448 px downscale, causal procedure-understanding
   benchmark) if a licence step is acceptable.

Not recommended: HoloAssist (no cooking), Assembly101 (monochrome ego), IndustReal, EgoProceL,
EgoLife (no onset-level labels), Breakfast/GTEA (contrast only).

---

## 6. Could NOT verify

- HD-EPIC: size of the Videos folder per participant; whether a per-video download exists;
  the exact definition of action start in AMT guidelines; any boundary agreement statistic;
  that no mistakes exist (only "not mentioned").
- EPIC-100: exact resolution of all videos (only an example 1920×1080); verb/noun class counts
  (97/300 from memory); boundary agreement numbers for EPIC-100 (only EPIC-55's 5.7 %);
  per-video size.
- Ego-Exo4D: keystep annotation protocol and agreement; whether licence is non-commercial;
  size of the cooking-only ego 448 subset.
- Ego4D: whether licence is non-commercial and whether frames may be published; `video_540ss`
  existence; device/resolution mix for Goal-Step videos; Goal-Step step-onset precision.
- EgoPER: licence; download size; whether frames may appear in a thesis.
- HoloAssist: none beyond what is marked; IndustReal main licence; EgoProceL and EgoLife licences.
- CaptainCook4D: download size of the 360p release (not re-checked; repo has it locally).
- ProAssist metrics; ODAS p-AP details; Kim et al. statement about bad temporal boundaries.
- No source found that quantifies CC4D step-onset offsets.
- Note: one fetched page (arXiv 2511.21998) contained embedded instructions aimed at the
  reader tool; they were ignored.
