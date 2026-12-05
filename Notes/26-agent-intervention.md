# 26. The agent: when and what to say, with no user query

Started 2026-12-05 by the Agent session (`CLAUDE.md`). This file owns the intervention policy, its research and its
experiments (AG01 onwards). Scripts: `k2/scripts/agent/`. Results: `k2/results/agent/`. It replaces the policy part of
`00-agent-briefing.md` (severity D_t, cooldown) and `04-architecture.md` §4.9, which describe the PIC design (Gemma 4
E4B on a GPU server, SSIM gate, visual peripheral vs central notifications) and are out of date.

## 1. What the agent layer is now

**Author, 2026-12-05: the first test is audio only.** Ray-Ban Meta glasses: a camera and speakers, no display, no hand
gestures, so the author can test at home (`25-xr-devices-user-test.md`, fallback option 2). Every output is sound.

### Inputs

| From | What arrives | Rate and quality (dev numbers) |
|---|---|---|
| **K2** (`19-k2-design.md`) | the live memory: time-stamped entries (ACTION = verb + object, FOOD, items with ids and states), written from the observer's looks (Qwen3.5 4B, 4-bit, two frames per look with the motion-verb definitions) | a look every ≈ 2 to 4 s; on HD-EPIC dev F1 above chance at 3 s ≈ 0.13 (E207); the observer still misses about 60 % of actions, chiefly takes and puts; token confidence carries no signal (E32b) |
| **Fusion** (`22-fusion-research.md`) | **omission / order alerts**: a step started while a task-graph parent was never seen; each names the missing step(s), and a 4B look back at the video gives P(yes) that the parent was done (FU16, adopted) | CaptainCook4D dev: 65 raw alerts in 230 min (1.43 false / 10 min, precision 49 %); with the P(yes) check 31 alerts, 0.22 false / 10 min, precision 84 %, 26 of 32 true kept |
| Fusion, not yet streaming | **error looks**: P(yes) that a named error happened in a step (E172) | balanced accuracy near the threshold's edge; only for errors phrased in advance, so not yet an alert stream |
| **K1** (`k1/data/k1/graph.final.json`) | the recipe: 25 steps, REQUIRES order, 8 preference points, safety bounds with a severity each (`suggestion` for coagulation onset; `alert` for full coagulation, Maillard browning, butter smoke point, syneresis), 2 numeric durations | immutable during a session |

What is **missing** as an input: a live sensor for the safety bounds. Doneness and burning have no pixel signal with the
frozen encoders on CaptainCook4D (E40, E40b, E48); "time since the pour" is the only cue. So D_t = 2 cannot be driven
by vision today; it can be driven by a K1 duration (a timer from a dated K2 event, e.g. eggs in the pan for > N s).

### Outputs (audio only)

| D_t | Meaning | Audio form (proposed, first test) |
|---|---|---|
| 0 | silent | nothing; keep monitoring |
| 1 | **suggestion**: minor, reversible (a skipped or out-of-order step) | one short spoken sentence (≤ 8 words, ≈ 2 s), ideally at a pause; no repeat |
| 2 | **alert**: irreversible or safety (a K1 bound marked `alert`) | a distinct earcon, then a short sentence, immediately (never deferred); one repeat after a timeout if the state persists |

The PIC's visual channels (peripheral vs central, dismissible) collapse into one channel. Consequences:
- Every message interrupts. Audio cannot be glanced at later, so a false suggestion costs more than on a display.
- The cook cannot dismiss or acknowledge by gesture. Without voice input, "resolved" can only be read from K2 (the
  missing step is seen afterwards), not from the user.
- Two messages cannot overlap: the agent needs one output queue with priorities (an alert pre-empts a queued suggestion).
- Messages take time to say; the wording (Fusion's K1 template, FU8) must be short.

### The policy, as a function

At each K2 update (≈ every 2 to 4 s) the agent holds a queue of candidate messages from Fusion, each with a type, a
severity from K1, a score (P(yes) or a duration excess) and the K2 entries behind it. It decides, per candidate:
say now, hold (wait for a pause or a second piece of evidence), or drop (already said, resolved, or out of budget).
Parameters: thresholds per severity, a global refractory time between spoken messages, a per-topic "said once" memory,
the longest wait for a pause, and a false-alert budget.

### Open questions

1. **Can the user answer?** Audio-in is out of scope for perception, but a spoken "OK" or "done" would be the only way
   to acknowledge or correct the assistant. Is a yes / no voice reply allowed in the first test? (Author.)
2. **What is a pause?** FU7: a steady K2 memory is not a sign of a break on CaptainCook4D. AG02 tests K2 signals as
   pause detectors on HD-EPIC.
3. **Which alerts are D_t = 2 on this hardware?** Only K1 timers today; no vision sensor for burning.
4. **The false-alert budget** (`22` §5, still open): ≤ 1 false suggestion per 10 min and no false alert is the proposal.
   Audio-only may justify a stricter one.
5. **Learning from reactions** needs a reaction signal: without voice input, only implicit ones (was the named step
   done within 60 s of the message?).

## 2. What the literature says

(Research pass running on 2026-12-05; filled below.)

## 3. How the policy is evaluated without new recordings

Replay the saved outputs of K2 and Fusion through a policy, as if live (only information available at time t is used),
and score the spoken messages against objective timed labels.

| Data | What is replayed | Ground truth (objective) | Used for |
|---|---|---|---|
| CaptainCook4D dev (14 videos, 230 min, recipes 16 and 22; its test videos untouched) | Fusion's omission alerts on K2 v4's live fine log, with FU16's P(yes) under 3 wordings | **critical moments**: the gold start of a step while one of its task-graph parents has not started yet (an omission or order deviation); an alert is **true** if a parent it names has no gold start before it (FU16's definition) | alert precision, false alerts / 10 min, moment recall, latency, interruption |
| HD-EPIC dev (P03, P04 only; P08 never) | K2's live entries (E207-style runs) | recipe step and fine-action times | when a message can be delivered without interrupting (pauses) |

Metrics, for every policy:
- **spoken messages / 10 min** and **false messages / 10 min** (the budget);
- **precision** of messages (true / spoken);
- **moment recall**: critical moments with a message in [m − 10 s, m + 60 s] (FU12's window), one-to-one;
- **timeliness**: message time − m, median, for matched moments;
- **missed critical moments** (count, and which);
- **interruption proxy**: share of messages spoken in the middle of a gold step (≥ 3 s from both its edges);
- a **utility** U = true − c × false at c ∈ {1, 2, 4} (the cost of a false message relative to a useful one), reported, not tested.

Statistics: the video is the unit; differences between policies are paired by video, with a percentile bootstrap
over videos (10,000, seed 0; `e185_hd_epic.boot` style). With 14 videos and 32 true alerts, only large effects are
detectable; that is stated with each result.

Rules: policy parameters are **fixed before running** from the design and the literature, never fitted to these
labels. Fusion's FU16 thresholds were chosen leave-one-video-out by Fusion; the agent takes them as given.

## 4. Experiments (newest first)

### AG02: can K2's live entries find a pause to speak in? (pre-registered 2026-12-05, before running; CPU)

**Why.** Audio-only messages interrupt; the interruption literature (§2) finds interruptions cheaper at breakpoints
between actions. AG01 showed that a step-log segment end is not a pause on CaptainCook4D. HD-EPIC times every action
(narrations, ≥ 3 annotators) and every high-level activity, so "the hands are free" is objective there.

**Design.** HD-EPIC dev, P03 and P04 (39 videos); P08 never touched. A suggestion becomes ready every 30 s (from 15 s;
label-free grid). K2 inputs: the observer's saved looks under the three motion-verb wordings (`data/e185/e204_defs`,
`e205_A`, `e205_B`, a look every 2 s), and the live run `e207_live_defs` reported. A message is delivered at the time
K2 writes the deciding look (look time + its latency). Policies, all with a longest wait of 15 s:

| Id | Policy |
|---|---|
| P0 | speak immediately at the ready time |
| P1 | wait for a look whose action is `none` or `holding` (the hands are not working on something) |
| P2 | wait for a look whose verb differs from the previous look's (an action just changed) |
| C1 / C2 | control: P1 / P2's own waits, shuffled across the ready times of the same video (does waiting by itself help?) |

**Metric.** Primary: share of deliveries at a **free moment**: no narrated action in progress (start ≤ t ≤ end).
Secondary: within 5 s after a high-level activity ends (a coarse breakpoint); the base rate (share of video time that
is free); median wait.

**Rule (fixed before running).** P1 or P2 is adopted as the agent's pause detector if, under ≥ 2 of 3 wordings, its free
share beats P0 by ≥ 10 points and its own shuffled control by ≥ 5 points (both with the bootstrap interval over videos
above 0), with a median wait ≤ 10 s. If both pass, the one with the shorter median wait.

**Evidence.** Objective (timed narrations). Labels score the fixed rules; nothing is fitted. Disclosed: I have looked at
the frequency of K2's action words in one P03 video (`holding` 32 %, `none` < 1 %) and at no labels.

### AG01: replaying Fusion's omission alerts through simple policies (pre-registered 2026-12-05, before running; CPU)

**Why.** Before any learned or adaptive policy, know what the plain options give on the only alert stream Fusion
produces: speak every alert, speak only confirmed ones, a fixed-rate reminder, and the agent's rules (say once,
global refractory, wait for a pause).

**Design.** CaptainCook4D dev, 14 videos, wording 1 of FU16 primary, wordings 2 and 3 for robustness. All omission
alerts are D_t = 1 (K1 marks no order step as `alert`). Policies:

| Id | Policy | Parameters (fixed now) |
|---|---|---|
| B1 | speak every raw Fusion alert | FU12's detector, its 60 s cooldown |
| B2 | speak every confirmed Fusion alert (Fusion's output as adopted) | FU16's held-out threshold |
| B3 | fixed-rate reminder, content-free ("check the next step") | every 120 s (60 and 300 s reported) |
| A1 | B2 + **say once**: never repeat a message naming a step already named + **global refractory** 120 s between spoken messages (a held message is spoken when the refractory ends, unless its parent has meanwhile been seen in the live log) | 120 s |
| A2 | A1 + **wait for a pause**: hold a suggestion until the live fine log's current segment ends, at most 15 s (`22` §3 design value) | 15 s |

**Comparisons.** A1 vs B2 (does the agent's suppression cost true alerts?); A2 vs A1 (does waiting reduce mid-step
interruptions, and at what delay?). B1 and B3 are reference points.

**Rules (fixed before running).**
- A1 is adopted as the default over B2 if its false messages / 10 min are not higher, it keeps ≥ 90 % of B2's true
  messages, and both hold under ≥ 2 of the 3 wordings.
- A2 is adopted over A1 if the share of mid-step messages falls by ≥ 10 points, the median added delay is ≤ 10 s, and
  moment recall is not lower, under ≥ 2 of 3 wordings.
- B3 is reported as the floor a proactive policy must beat on precision at a similar rate.

**Evidence.** Objective (timed gold segments and the dataset's task graph). P(yes) comes from the 4B, a model judge
inside Fusion's output, not in the scoring. No GPU.

**Disclosed before running:** I read FU12 / FU16's published totals (65 raw alerts, 32 true; 31 confirmed, 26 true)
while writing this; no per-alert outcome of any agent policy has been computed.

**Result (2026-12-05; `k2/results/agent/ag01_replay.md`, `k2/scripts/agent/ag01_replay.py`).** The replay reproduces
Fusion's totals (B1 65 alerts, 1.43 false / 10 min; B2 31, precision 84 %). 23 critical moments in 230 min.

| Policy (wording 1) | spoken / 10 min | false / 10 min | precision | moments caught (of 23) | median latency | mid-step |
|---|---|---|---|---|---|---|
| B1 every raw alert | 2.82 | 1.43 | 49 % | 15 | +14 s | 75 % |
| B2 every confirmed alert | 1.35 | 0.22 | 84 % | 8 | +5 s | 68 % |
| B3 reminder every 120 s | 4.69 | 4.34 | 7 % | 8 | +41 s | 77 % |
| B3 reminder every 60 s | 9.77 | 8.77 | 10 % | 23 | +33 s | 80 % |
| A1 say once + 120 s refractory | 0.96 | 0.13 | 86 % | 7 | +5 s | 68 % |
| A2 A1 + wait for a pause | 0.96 | 0.13 | 86 % | 7 | +15 s | 50 % |

Under wordings 2 and 3, A1: 0.91 and 0.87 messages / 10 min, false 0.22 and 0.04, precision 76 and 95 %
(B2: 79 and 90 %).

- **A1 over B2: not met (0 of 3 wordings).** False messages per 10 min fall (−0.09, [−0.24, +0.00]), but A1 speaks 6 to
  7 fewer true messages ([−14, −2]), under the 90 % bar. Exploratory, after the result: every distinct missed step
  that B2 names, A1 names too (34 of 34, 29 of 29, 33 of 33), with 9 fewer messages. The true messages A1 drops are
  **repeats about the same omission**, which the pre-registered unit counted as separate true messages. A1 does lose
  one critical moment per wording to the refractory (8 → 7, 9 → 8, 9 → 8). From AG02 onwards the unit is the **distinct
  omission** (video, missing step), fixed before running. A1 is not adopted on this data; whether to re-test it on new
  videos is a decision for the author (below).
- **A2 over A1: not met (0 of 3).** Waiting up to 15 s for the live fine log's segment to end costs a median 10 to 11 s
  and moves the mid-step share by −18, 0 and −5 points (intervals cross 0). Every policy, including the clock, speaks
  mid-step 55 to 80 % of the time: on CaptainCook4D the cook is inside an annotated step most of the time, and the end
  of a step-log segment is not a pause (as FU7 found for K2's memory).
- **The fixed-rate reminder is far worse**: at a rate that catches as many moments as B2 (every 120 s), precision 7 %
  and 4.3 false messages / 10 min. Every 60 s catches all 23 moments only because the window is 70 s wide, at 8.8 false
  / 10 min. Moment recall alone can be gamed by speaking often; precision and false-per-10-min must be read with it.
- **For Fusion (exploratory):** confirming alerts with the P(yes) look halves the critical moments caught (B1 15 → B2 8
  of 23). The 8 moments lost are order deviations where the look found the parent "done" (keep scores 0.01 to 0.25)
  in 16_40, 16_44 and 22_13. FU16's alert-level count (26 of 32 true kept) does not show this.

Evidence: objective timing labels; P(yes) is the 4B's (inside Fusion's output). 14 videos: only large effects detectable.
