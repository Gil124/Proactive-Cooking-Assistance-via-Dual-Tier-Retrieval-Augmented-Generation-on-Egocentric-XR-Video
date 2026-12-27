# 27. Meta's open releases, running heavier models, and what a live Ray-Ban test needs

Research of 2026-12-27 (web pages read; no third-party code executed). **[U]** = not verified in a primary source.
Muse rows completed the same day after the author pointed out the other Glimmer versions and Muse Ember.

## 1. Meta's releases, by use for this thesis

| Release | What it is | Fits the 16 GB Mac? | Use here |
|---|---|---|---|
| **EgoProactive** (`facebook/wearable-ai`, arXiv 2606.04970, all authors at Meta) | 700 sessions, 31.4 h, filmed on Ray-Ban Meta glasses at home; 174 are cooking; each interval labelled *stay silent* or *interrupt* with the sentence to say; 247 of the 700 have a scripted omission, reordering or substitution | data: about 23 GB with videos | **The closest dataset to this thesis.** Tests when to speak, on the author's own glasses. Gated (the author must request access). Dataset licence CC BY-NC 4.0; showing frames is not addressed. Only a validation split. No egg recipe seen [U] |
| **V-JEPA 2** ViT-L with the Something-Something head (2025) | video encoder with a ready classifier of hand motions, 376 M parameters, MIT | yes: 0.61 s per clip measured here | E223: a take / put specialist beside the 4B: **met** (+0.040 above chance at 3 s); live form in E226 |
| V-JEPA 2.1 (2026-03-16) | smaller encoders (80 M, 300 M); no ready action heads listed | yes | only if E223 is promising (needs a trained head) |
| Muse Glimmer 1.5 (2026-12-18) and 1.0 (August 2026) | 30B text, image and video models, Apache 2.0. Meta's versions differ in compression and format (full, INT4, NVFP4, GGUF, ExecuTorch), not in size; the 3B "assistant" files only speed up the 30B | Meta's own: no (about 16 GB at 4 bits). Copies by others at about 2 bits: 8.6 to 11 GB plus about 1.7 GB for vision, so perhaps, barely [U] | the RTX 5090 (32 GB) as a stronger observer; on the Mac only an offline check |
| Muse Ember 1.0 (2026-11-09), 1.1 (2026-12-08) | Meta's smallest Muse model; reads images and video; size not disclosed | **no weights published**: only through Meta's hosted service | none: the thesis uses no API models |
| Muse Spark Open | 816B, gated, own licence | no | none |
| SAM 3.1 (2026-03-27) | finds and tracks objects from a text prompt, 848 M; gated, SAM licence | CUDA documented, Mac not | object identity, not take / put; low priority |

No Meta vision model under 2B parameters released from June to December 2026 was found (one listing was cut off, so
this is not exhaustive).

## 2. Papers

- **Plan, Watch, Recover** (the EgoProactive paper): keeping an explicit plan (steps done, current, next) in view raises
  average procedure completion from 20 % to 27 % on three models of 27B to 31B. Supports the K1 + K2 design. Even
  large models finish at most 26 % of a procedure's interventions before their first error.
- **Speak When You See It** (2611.30895, not Meta): a timer that never looks at the video scores as well as published
  systems on two cooking benchmarks. **Every alert result here should be compared with a timer that sees nothing.**
- **APM-Bench** (2609.37559, not Meta): on HD-EPIC and EgoLife, text memory is about 7.75 KiB per hour of video against
  3 GiB for raw video, for a few points less. Supports K2's written memory.
- **VisionClaw** (2604.03486, not Meta): Meta glasses → phone → assistant at about 1 frame per second; cloud model.

## 2b. Newer Qwen models and OpenRouter's video benchmark (2026-12-27)

| Model | Fits the 16 GB Mac? | Use here |
|---|---|---|
| Qwen4 35B-A3B (2026-12) | no: 114 GB as published | none now. Smaller Qwen4 models are reported as promised, no date [U] |
| Qwen3.8 27B (2026-08) | only squeezed: Ternary Bonsai 2.5, 2-bit, 8.6 GB | **E224**, ceiling check |
| Qwen3.5 2B, 4B, 9B (2026-02) | yes | still Qwen's newest general vision models under 10B on its Hugging Face page; all tested |

OpenRouter's VGI-Bench (439 multiple-choice questions on long videos, run of 2026-12-27): Qwen4 35B-A3B 53.0 %, Gemma 4 31B
52.0 %, Qwen3.8 27B 47.1 %, Muse Glimmer 1.5 40.5 % (± 26 points, unstable), Qwen3.5 9B 39.6 %. No score for the 4B or for
Bonsai. It tests questions about long videos, not naming a hand action in two frames, so it picks candidates only.
Sources: https://huggingface.co/Qwen ; https://openrouter.ai/benchmarks/vgi-bench ;
https://huggingface.co/prism-ml/Ternary-Bonsai-2.5-27B-mlx-2bit

## 3. Running heavier models: Magnitude

`magnitudedev/magnitude`, Apache 2.0, version 0.3.55 (2026-12-26), 25.6k stars: spreads a model over GPU, RAM and SSD.
Very likely the repository the author meant (to confirm).

- SSD streaming only helps mixture-of-experts models; a dense model must fit in memory.
- Candidate: Qwen3.6 35B-A3B, text and image, 13.9 GB at 2 bits, 24.2 GB at 4 bits.
- No published result on a 16 GB Mac and no image-reading speed; the smallest Mac measured has 32 GB. Token
  probabilities (needed for FU19's P(yes)) are not documented, and nothing was found about telemetry.
- Reading: worth a timing test as an offline judge or reader; not expected to keep up as the live observer [U].
  Installing it runs third-party code, so it needs the author's yes.

## 4. The live test with the author's glasses

| Part | State |
|---|---|
| K2 live on frames from the network | **built** (`k2/scripts/live_glasses.py`), tested with a dataset video played as a phone would: 961 frames over 4 min, 145 looks, 1.65 s a look, answer 1.77 s after its frame (one short video, on the same Mac) |
| Sound: lines to speak | the Mac queues them (`/say`); the phone must read them aloud |
| Pan check ("cooking for N minutes") | wired; not triggered in the 4-minute test |
| Phone app: glasses → phone → Mac, and speech back | **missing**; Meta's CameraAccess sample gives the frames in the app, not the sending |
| Meta developer access | **author**: since 2026-12-09 Developer Mode needs a verified organisation (identity or business) and a designated test account; Portugal's support not confirmed [U] |
| "Did you skip…?" alerts in the author's kitchen | **missing**: the step tracker is trained on CaptainCook4D's two recipes and has never seen this kitchen or recipe |

Facts for the app (Meta's toolkit 1.2.0, 2026-12-17): iOS 17.2+ with Xcode 26.4+ (27.3 is installed) or Android 10+;
504 × 896 at 7 fps is enough; opt out of analytics in the app's settings file. On iOS the glasses' stream can make the
phone join the glasses' own Wi-Fi, which could cut the link to the Mac: test this first. Portrait frames are squeezed
to K2's square input, unlike HD-EPIC's square ones: check on the first recording.

**Order.** (1) stream and record, listening only; (2) the pan check and the sound path; (3) one plain cook of eggs as a
control plus labelled recordings; (4) skipped-step alerts once the step tracker works on those recordings.

## Sources

https://huggingface.co/datasets/facebook/wearable-ai ; https://arxiv.org/abs/2606.04970 ; https://arxiv.org/abs/2611.30895 ;
https://arxiv.org/abs/2609.37559 ; https://arxiv.org/abs/2604.03486 ; https://github.com/facebookresearch/vjepa2 ;
https://huggingface.co/facebook/vjepa2-vitl-fpc16-256-ssv2 ; https://research.meta.ai/blog/muse-glimmer-1-5 ;
https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B ; https://github.com/facebookresearch/sam3 ;
https://research.meta.ai/blog/muse-ember ; https://research.meta.ai/blog/muse-ember-1-1 ; https://dev.meta.ai/docs/muse-ember ;
https://huggingface.co/magnitudedev/Muse-Glimmer-1.5-30B-GGUF ;
https://github.com/magnitudedev/magnitude ; https://magnitude.dev/benchmarks ;
https://magnitude.dev/models/qwen3.6-35b-a3b ; https://wearables.developer.meta.com/docs/develop/verification/ ;
https://wearables.developer.meta.com/docs/getting-started-toolkit ; https://github.com/meta/meta-wearables-dat-ios
