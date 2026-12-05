# 26. The agent: when and what to say, with no user query

Started 2026-12-05 by the Agent session (`CLAUDE.md`). This file owns the intervention policy, its research and its
experiments (AG01 onwards). Scripts: `k2/scripts/agent/`. Results: `k2/results/agent/`. It replaces the policy part of
`00-agent-briefing.md` (severity D_t, cooldown) and `04-architecture.md` §4.9, which describe the PIC design (Gemma 4
E4B on a GPU server, SSIM gate, visual peripheral vs central notifications) and are out of date.

## 1. What the agent layer is now

**Author, 2026-12-05: the first test is audio only.** Ray-Ban Meta glasses: a camera and speakers, no display, no hand
gestures, so the author can test at home (`25-xr-devices-user-test.md`, fallback option 2). Every output is sound.

### The goal: proactive, but not a "meat robot" (author, 2026-12-05)

The agent must be **proactive** (it speaks with no user query) and must **not reduce the cook to a "human centaur" /
"meat robot"**. The author's own notes (Obsidian `Thesis/Ideas.md`, read 2026-12-05) define the "human centaur
problem" as **agency decay**: the cook comes to depend on the assistant and loses skill. The defences listed there are
fading (support withdrawn as competence grows, Vygotsky's zone of proximal development), reflective prompts that the
cook "can answer visually" (by doing, not by talking), a knowledge graph of what this cook has learned, adjustable
autonomy, and transparency; and "intervene only when it detects a mistake or the user appears stuck" (YETI). The same
note says the premise is to be *defended*, not proved long-term. The reverse centaur (the machine as head, the person
as body, as in voice-directed warehouse picking) is the extreme case of the same problem. The cook keeps the decisions
and the skill; the assistant says what the cook would want to know and otherwise stays quiet.

Design rules that follow, and where the current design stands:

| Rule | Current design | Status |
|---|---|---|
| Inform or ask, never command (except safety) | hints are questions ("Did you skip …?"); the pan check is an invitation ("check it") | met |
| No step-by-step dictation | no next-step guidance at all; only deviations are spoken | met |
| Sparse | ≈ 5 hints per hour (AG04), 1.5 pan checks per hour (AG09 replay), against ≈ 60 messages per hour for a step-by-step guide on the same videos (232 steps in 3.84 h); the fixed-rate reminder (AG01 B3: 4.7 per 10 min, 7 % precision) is the meat-robot extreme and is rejected | met on dev |
| Say it once, leave the decision to the cook | say once (AG01, AG04); no repeats of hints; no nagging | met |
| A valid alternative is not an error | Fusion's FU28 "role groups": a K1 rule is met when any recipe's parent for it has been seen (butter, oil or spread butter all satisfy fat-before-eggs); with oracle labels, false alerts 416 → 121 and all 463 real omissions still alerted. Seasoning never alerts (no REQUIRES edge). The rest is K1 data: compound steps hide cracking and the fat / heat roles, so those steps are held (`policy.HOLD_K1`) until K1 is atomic | **mostly met**; the K1 atomic-step bump follows the author's own preference of 2026-10-23 but is a K1 version change (proposal) |
| Does not create dependence | not measured | pilot interview: did the cook start waiting for the assistant? |

**Two mechanisms from the author's notes, now in `k2/scripts/agent/policy.py` (design, not validated: there is no
multi-session data with hints):**
- *Answered by doing.* A hint is a question the cook answers with their hands: if the named step is seen within 60 s,
  the hint counts as acted on. No voice reply is needed, which also fits "audio is out".
- *Fading by competence.* Per cook and step, each session in which the cook did the step with no hint raises that
  step's bar: p*_step = 1 − (1 − p*) · 0.5^k (2/3 → 5/6 → 11/12 → 23/24; k capped at 3). A hint that was needed and acted
  on does not fade; safety never fades. The learner state is a small JSON per cook, the seed of the "knowledge graph of
  what the user knows" in the notes. Tested on a toy session: after one unprompted whisk, a weak whisk alert
  (P(true) 0.78) stays silent and a strong one (0.93) is spoken.
- Still open from the notes: **"when the user appears stuck"** (YETI's second trigger). Neither dataset labels being
  stuck; a candidate K2 signal is a long run of searching actions (opening, taking, putting back) with no step progress.
  HD-EPIC dev narrates about 53 searches ("look for" 47, "search (for)" 6; e.g. "I'm looking for a specific spoon …
  but I don't find it"): enough to test a *searching* detector objectively. The useful message there ("the spoon is by
  the sink") needs K2's item memory, so it is a joint K2 / agent experiment; proposed, not run.

**Measure it:** beside timeliness and precision, every policy reports *directiveness*: spoken messages per hour and
the share worded as commands.

**Evidence (`26c-agency-literature.md`, 44 sources).** "A reverse centaur is a machine augmented by a human"
(Doctorow, 2024) [V]. Unaided spatial memory fell with more GPS use (r = −0.68 over about 3 years, Dahmani & Bohbot
2020) [V]; sense of agency falls as automation rises (Berberian et al. 2012) [V]; directives and "should" statements
lower perceived autonomy, giving time and praising progress raise it (Reeve & Jang 2006, 72 pairs) [V]; a
high-frequency proactive assistant was preferred by 47 % against 90 % for the normal one (Chen et al., CHI 2025,
N = 65) [V]; home cooks improvise all the time (Barquero et al., DIS 2024) [V]; fading cues gave better unaided
retention (VR piano, N = 30) [V]. Voice picking in warehouses is the framing case, but measured evidence is thin (one
study: less autonomy, Cragg & Loske 2019) [V]. No cooking assistant has been tested for retained skill once removed.

**Rules added (2026-12-05):** say what was seen and leave the decision ("Did you skip …?"); automate the seeing, not
the deciding; a deliberate deviation is asked about once, then treated as the cook's choice; hints should come at the
last moment the step can still be recovered (Fusion's omission alerts already fire when the next step starts);
low-severity hints should fade for a cook across sessions, safety alerts never; the cook sets how talkative it is
(the cost ratio in `policy.COSTS` is that dial).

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
- **Measured (2026-12-05, macOS's local `say` voice, AG04's 18 hints):** naming every missing step, hints were a median
  15 words and 4.0 s, up to 34 words and 12.2 s ("Did you skip Chop 1 green chilli and Chop 1 tsp cilantro and …").
  Design rule now in `k2/scripts/agent/policy.py`: name the first missing step in at most 6 words, then "and N other
  steps"; every named step counts as said. Median 10 words, 2.9 s, at most 4.2 s; the decisions are unchanged (the
  replay check still matches AG04 exactly). After `26b` (2026-12-05): 5 words of the name, then "and N more", no earcon:
  median 9 words and 2.5 s, at most 11 words and 3.8 s. The K1 phrases ("add salt") would be shorter still once Fusion names K1
  nodes rather than the dataset's step text.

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

Full review with 58 sources, marks [V] (checked in the source) / [U] (not checked) and Zotero status:
`26a-agent-literature.md`. The points that shape the policy:

| Question | Finding | Source |
|---|---|---|
| When to interrupt | Between subtasks: 56 % less annoyance than mid-task, 43 % less than random [V]; deferring notifications to breakpoints lowers frustration [V]; the right breakpoint type (coarse / fine) depends on the content [V] | Adamczyk & Bailey 2004; Iqbal & Bailey 2008 (T125) |
| How to threshold | Act iff p > p* = C_FA / (C_FA + C_miss); adding a middle option gives two thresholds and three regions (nothing, suggest, act), i.e. our τ1 / τ2 [V] | Horvitz 1999 (T126) |
| Deliver, defer or drop | ProMemAssist: deliver if utility > 0.75, queue if in (0, 0.75], discard otherwise; 130 vs 332 messages, 24.6 vs 9.3 % positively engaged, lower frustration (p = .043) [V] | Pu et al., UIST 2025 (T134) |
| False alarms | People respond at the alarm's hit rate (≈ 90 % probability-match) [V]; below ≈ 0.70 reliability, automation is worse than none [V, abstract]; false alarms hurt more than misses [U] | Bliss 1995 (T130); Wickens & Dixon 2007 (T129); Dixon et al. 2007 (T128) |
| Repeats | Each extra reminder lowers acceptance by ≈ 30 % [V, abstract]; duplicates are 81 to 99 % of the extra replies of learned streaming speakers [V]; removing Dispider's "already answered" token makes it answer too often (F1 36.1 → 20.1) [V] | Ancker 2017; ProactiveVideoQA (T118); Dispider |
| Delay as a filter | A 14 to 19 s alarm delay would remove 50 to 67 % of ignored ICU alarms [U] | Görges 2009; Paine 2016 (T132) |
| Learned speakers | All decide speak / silent per frame with a validation-picked threshold (VideoLLM-online, ProAssist θ 0.2 to 0.5, StreamBridge α = 0.35, Dispider, MMDuet); timing error ≈ 2 s; low precision on mistakes (CaptainCook4D: LiveMamba mistake F1 0.13; Qwen3.5 2B base P 0.02 / R 0.44) [V] | T12, [26], T160, T116, T163, T55 |
| AR task assistants | YETI: SSIM + object-count change, 5 s window, P 41.9 / R 88.3 [V]; PrISM-Observer: remind at E[D] − 15 s, "forgotten" at E[D] + 15 s, 22 of 25 forgotten-step notices correct [V]; Sensible Agent: lower workload but slower (28.5 vs 16.4 s) [V] | [8], T100, [9] |
| Learning from reactions | HeartSteps V2: Thompson sampling with a decaying "dose" (× 0.95 per decision point) that raises the bar for the next message; send probability clipped to [0.1, 0.8] [V] | Liao et al. 2020 |
| Thresholds with guarantees | Conformal risk control / Learn-then-Test; with 14 calibration videos and a cap of 5 false alerts per video the slack is ≈ 0.33 alerts per video, too loose: needs a tight cap or more videos [V] | T137, T138 |

**What changes for audio only.** The literature's "peripheral, dismissible" suggestion does not exist on the glasses:
every message is heard. So (1) the suggestion threshold should sit at the strict end (cost ratio C_FA : C_miss = 2 : 1
gives p* ≈ 0.67); (2) the budget proposed by the review, at most 6 spoken suggestions per hour in total and at most 1
false alert per hour, is a reasonable first target; (3) say-once memory matters more (repeats are the worst noise);
(4) waiting for a breakpoint is the main tool the literature offers, so the agent needs a breakpoint signal (AG02).

**Audio only (second review, `26b-audio-literature.md`, 33 sources).**

| Question | Finding | Strength |
|---|---|---|
| Will hints be accepted? | No published acceptance rate for proactive spoken hints while cooking, nor for audio prompts on camera glasses. Smart-speaker "good time to talk?" probes at home were refused 47 % of the time (3,572 answers) | [V] abstract (Cha et al., IMWUT 2020) |
| What drives acceptance? | Appropriateness, not usefulness: overall impression r = .925 with appropriateness, .517 with usefulness; suggestions rated better than imposed help | [V] (Reicherts et al., CUI 2021, N = 47) |
| A cue before speaking? | In a kitchen, a sound "access ritual" followed by waiting for the user was missed, so the help never came; a yes / no follow-up got one-word "yes" replies. People want a cue or permission first, except for urgent or health matters | [V] (Jaber et al., CHI 2024; Zargham et al., CUI 2022, N = 15) |
| Alarm sound | One urgency-coded earcon that is itself the alarm (≈ 6 pulses / s, ≈ 800 Hz, 15 to 25 dB above the masked level), then speech at once; a generic tone before a voice warning did not speed responses | [V] FHWA 2004; Edworthy 1991 |
| Message length | One unit of information, about 5 to 9 words (2 to 3.5 s) for a hint, 1 to 4 words for an alarm | moderate (FHWA; Vilimek 2005) |
| Noise | A range hood at full speed exceeded 57 dB(A) in all 14 homes measured | [V] abstract (Singer et al.) |
| Replies | Cooks say "okay" anyway (24 % of turns); spoken yes / no answers caused frequent errors in homes: allow an optional one-word reply, never require one | [V] (Vtyurina CHI 2018; Wei CHI 2022) |
| Timing | Guidance valued at step transitions and silence during steady work; 20 % found guidance too long | moderate (Pro²Assist, T122) |

**Changes to the design (2026-12-05):** a D_t = 1 hint has **no earcon by default** and starts with its topic (a soft
chime is the pilot's first A/B, never chime-then-wait); a D_t = 2 alert is one urgency-coded earcon, then ≤ 4 words at
once; hints ≤ 9 words; loudness set from a sound-level measurement at the ear with the hood on; each hint said once.
**The pilot needs scripted mistakes:** a 5 to 10 min egg session at 1 to 6 hints per hour would usually hear none
(`26b` §(c) lists the pilot measures).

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

### AG10: does the food-in-pan state end when cooking ends? (pre-registered 2026-12-05, before running; CPU)

**Why.** AG09: K2's FOOD state starts a cooking timer well. A "running long" alert also needs the timer to stop: if the
state outlives cooking, the alert is false; if it stops early, a real overrun is missed.

**Design.** AG09's data, gold intervals and state. A state episode starts as in AG09 and ends at the last state look
before a gap of ≥ 60 s with no state look (a cook may look away from the pan for up to a minute; design value). For each
gold interval caught in AG09, the episode that caught it: end error = episode end − interval end. Reported: the share of
those episodes ending > 60 s after the interval (would-be false "running long" time).

**Rule (fixed before running).** The state can stop the timer if, under ≥ 2 of 3 wordings, the median |end error| is
≤ 30 s and ≤ 20 % of episodes end > 60 s after their interval.

**Evidence.** Objective. Disclosed: AG09's results are known; the 60 s gap is a design value set now, not tried.

**Result (2026-12-05; `k2/results/agent/ag10_pan_state_end.md`).**

| Run | intervals with an episode starting in them | median end error | median abs. end error | ending > 60 s late |
|---|---|---|---|---|
| wording 1 | 28 | +3 s | 25 s | 32 % |
| wording 2 | 31 | +14 s | 22 s | 39 % |
| wording 3 | 29 | +5 s | 22 s | 31 % |
| live | 28 | +5 s | 11 s | 29 % |

- **Not met (0 of 3):** the typical end is close (22 to 25 s), but about a third of episodes outlive cooking by more
  than a minute. "Food in the pan" is not "food on the heat": food stays in the pan after the hob is off or while it
  waits to be served. (28 to 31 intervals here, not AG09's 48 to 51, because one long episode can span several
  intervals and only the one it starts in is scored.)
- **Design consequence (proposal):** a "running long" message from this timer is **D_t = 1, worded as a check**
  ("The eggs have been in the pan for three minutes: check them."), not a D_t = 2 alarm, until an off-heat signal
  exists. A third of such checks would come when cooking is already over; at one check per session that is a small,
  explainable cost. D_t = 2 stays reserved for a stronger signal (none today).
- Implemented in `k2/scripts/agent/policy.py` (`food()`): one check, "The pan has been cooking for 3 minutes: check it."
  (neutral words: K2's food names can be wrong); `CHECK_AFTER` = 180 s is a design value for the author to set.
- Replayed on all 39 HD-EPIC dev videos (live run; descriptive, the delay was not tuned): 18 checks in 11.8 h
  (1.5 per hour), in 12 videos; 11 of the 18 (61 %) fall during a gold cooking step or within 60 s after it.

### AG09: can K2's FOOD state ("eggs in the pan") start a cooking timer? (pre-registered 2026-12-05, before running; CPU)

**Why.** AG08: the brief event (food going into the pan) is mostly missed. But K2's FOOD line describes food in a pan
or pot on 12.7 % of HD-EPIC dev looks ("scrambled eggs, yellow and fluffy in the pan"; label-free count). A state seen
over several looks may start a timer where the event does not.

**Design.** HD-EPIC dev (P03, P04). Gold cooking intervals: the `step_times` of recipe steps whose text contains fry,
cook, simmer, boil, saut, scramble or toast (`complete_recipes.json`), per video, segments merged when ≤ 60 s apart.
K2 state: a look whose FOOD text names a pan, pot, wok or saucepan; the state **starts** at the first look of 2 such
looks within 3 consecutive looks. Per gold interval: caught if a state start falls in [start − 10 s, end]; onset error
= state start − interval start. Per look: state precision = share of state looks inside a gold interval (± 10 s).
Three wordings (`e204_defs`, `e205_A`, `e205_B`); live reported.

**Rule (fixed before running).** The state can start a cooking timer if, under ≥ 2 of 3 wordings, it catches ≥ 50 %
of the gold intervals with a median onset error ≤ 30 s, and state precision ≥ 50 %.

**Evidence.** Objective (HD-EPIC step times). Word lists fixed now; nothing fitted. Disclosed: the 12.7 % count and its
most common texts (above), no labels.

**Result (2026-12-05; `k2/results/agent/ag09_pan_state.md`).** 66 gold cooking intervals in 18 videos.

| Run | intervals caught | median onset error | state precision |
|---|---|---|---|
| wording 1 | 48 / 66 (73 %) | 0 s | 69 % |
| wording 2 | 51 / 66 (77 %) | 0 s | 69 % |
| wording 3 | 50 / 66 (76 %) | −1 s | 69 % |
| live | 50 / 66 (76 %) | −1 s | 69 % |

- **Met under 3 of 3 wordings.** Where the event fails (AG08), the state works: K2's FOOD line says the food is in the
  pan at the moment a cooking step starts, and it is inside a cooking step 69 % of the time it says so.
- **Chance check (post hoc, disclosed; the rule had none):** looks inside a cooking interval are 19 % of all looks
  (precision 69 % is 3.6 times that); with K2's state starts shifted at random, 36 to 38 % of intervals are "caught"
  (73 to 77 % real). The result is well above chance.
- **Consequence:** the D_t = 2 timer for the home test starts from K2's FOOD state ("eggs in the pan" in 2 of 3
  looks), not from the step log (AG06 / AG07) or a pour event (AG08). How long the state lasts against a K1 duration
  is the alert; whether the state's *end* tracks the end of cooking is tested next (AG10). Gold cooking intervals come
  from step-text keywords, a coarse definition.

### AG08: can K2 start a cooking timer? "Food into a pan or pot" events on HD-EPIC (pre-registered 2026-12-05, before running; CPU)

**Why.** AG06 / AG07: timers driven by the step log fail. The proposed D_t = 2 path starts a timer from an event K2
sees itself: food going into a pan or pot (the start of heating). HD-EPIC times every such action (objective).

**Design.** HD-EPIC dev (P03, P04; 39 videos). Gold events: narrations whose verbs include pour, add, put, place,
transfer, tip or empty and whose nouns include pan, pot, wok or saucepan (any form). K2 detections: looks whose ACTION
verb is pouring, adding or putting and whose action text names a pan, pot, wok or saucepan; consecutive detections
within 4 s count once. Matching one-to-one, a detection within [−2, +5] s of a gold start. Three wordings
(`e204_defs`, `e205_A`, `e205_B`), live `e207_live_defs` reported. Chance: K2's detections shifted circularly by a
random offset per video (100 shifts, seed 0).

**Rule (fixed before running).** K2 can start a cooking timer if, under ≥ 2 of 3 wordings, recall ≥ 50 % and
precision ≥ 50 % at [−2, +5] s, with recall at least 20 points above chance.

**Evidence.** Objective. Nothing is fitted; the word lists are fixed now. Disclosed: I counted 229 egg narrations in
P03 / P04 (pick up 53, crack 9) and nothing about pans.

**Result (2026-12-05; `k2/results/agent/ag08_pan_events.md`).** 315 gold events in 28 videos. **Not met (0 of 3):**
recall 10 to 11 % (live 15 %), precision 23 to 29 % (live 31 %), chance recall 2 %. K2 sees these events five times
more often than chance but far too rarely to start a timer: a pour or put into a vessel is a brief hand action, the
kind the observer misses most (E201: takes and puts are 78 % of HD-EPIC's actions and mostly lost). The gold list is
broad (it includes putting a pan on the hob), which the K2 side also names. **Consequence:** K2 cannot yet drive a
cooking timer from an event; D_t = 2 for the home test needs either the observer improvements K2 is working on
(`fix-observer-bottleneck`) or a state rather than an event (food seen in the pan across several looks), which I test
next if it can be scored objectively.

### AG07: a timer anchored on the step's first sighting, stopped by the next step (pre-registered 2026-12-05, before running; CPU)

**Why.** AG06 failed because the live log's run of a cooking step breaks up. A timer need not follow the run: start it
at the step's first live segment and stop it only when a task-graph child of the step (a step that must follow it)
appears in the live log.

**Design.** AG06's data, truth and margin; one change: the hint fires at first live start + stated + 15 s unless a
child of the step has a live segment starting before then. Steps absent from the live log give no hint.

**Rule (fixed before running).** AG06's: precision ≥ 70 % and recall ≥ 50 % of overruns. Disclosed: I saw AG06's
per-instance table (starts, runs, overruns) before writing this; the alternative is the obvious one, not tuned to it.

**Result (2026-12-05; `k2/results/agent/ag07_anchor_timers.md`).** **Not met:** 8 hints, 2 on overruns (precision
25 %, recall 50 %), and one of the two fires 581 s before the gold overrun (anchored on a wrong early sighting): in
effect one useful hint in 14 instances. Anchoring removes the fragmentation but exposes the other problem: the live
log calls the step at the wrong time. **Conclusion for D_t = 2:** neither timer drives an alert on CaptainCook4D's
cooking steps. A timer for the egg test should start from an event K2 itself sees reliably and that does not depend on
step recognition (for example, K2's ACTION "pouring" with FOOD egg into the pan), and stop on a K2 event ("putting" the
pan off the heat, or eggs on a plate). That is a proposal for the home recordings; CaptainCook4D has too few timed egg
steps to test it.

### AG06: timer hints from a step's stated duration, driven by the live step log (pre-registered 2026-12-05, before running; CPU)

**Why.** Without a vision sensor for doneness, the only D_t = 2 path is a K1 timer ("Cook eggs", 60 s; "push spatula
through eggs", 30 s) started and stopped by the live step log. Before relying on it, test the mechanism on the steps of
CaptainCook4D that state a duration, where the gold segments give the true duration (objective).

**Design.** Recipe 16 (scrambled eggs), 5 dev videos; the three steps with a stated duration: "Cook covered for 1
minute or until the tomatoes soften", "Cook for 1 minute, mixing everything", "Keep mixing with a spatula for 3 minutes
or until the eggs are almost cooked". Timer: starts at the first segment of the step in the live fine log (K2 v4,
E100c, as Fusion uses), stops when the live log moves to another step for ≥ 5 s; a hint fires when it runs past the
stated duration + 15 s (`policy.MARGIN`). Truth: the gold step lasted longer than stated + 15 s (an **overrun**).
Reported: |live start − gold start|, hints, overruns, precision, recall, hint time − gold overrun time.

**Rule (fixed before running).** The timer path is usable for the prototype if precision ≥ 0.7 (`26a`: below that,
automation is worse than none) and it catches ≥ half the overruns. At most 15 step instances: a feasibility check,
not an adoption on its own; "or until" makes two of the durations soft, so an overrun is not always an error.

**Evidence.** Objective (gold segments). Disclosed: I listed which steps state durations; no durations or outcomes seen.

**Result (2026-12-05; `k2/results/agent/ag06_timers.md`).** 14 timed step instances in 5 videos; 4 gold overruns.
**Not met:** 1 timer hint, and it was false (precision 0 %); 0 of 4 overruns caught. The live step log cannot hold a
timer on these steps: its runs are fragmented (6 to 43 s where the gold step lasts 47 to 173 s, so the timer stops
early), 2 instances are absent, and 4 are dated 2 to 13 min away from the gold step (another moment called by that
name); the median start error is 52 s. Cooking steps such as "keep mixing" and "cook covered" are long and visually
static, which is exactly where a per-second step head drops out. The D_t = 2 timer path is **not usable** with
continuity of the live step log; AG07 tests a start-anchored timer stopped by the next step.

### AG05: the cost threshold on Fusion's three-wording stream (pre-registered 2026-12-05, before running; CPU)

**Why.** Fusion's FU19 averages the look's P(yes) over its three wordings: 84 % of true alerts at 0.30 false / 10 min,
robust to wording (message from the Fusion session, FU19 / FU21). It costs three looks per window instead of one. Does
the agent's AG04 rule (say once; speak iff calibrated P(true) ≥ 2/3) gain from it enough to pay for the looks?

**Design.** AG04 exactly, with one change: the per-window P(yes) is the plain mean over the three wordings (FU19's main
arm, `fu19_ensemble.mean_win`, calib off), so one stream instead of three. Calibration again on the other videos.
**Metric correction (from FU21):** a wrong alert can fall in a critical moment's window by timing, so from AG05 on a
moment counts as caught only by a *true* message.

**Rule (fixed before running).** The agent uses the FU19 stream if H1 on it names ≥ 31 distinct true omissions (the
median of H1 over the three single wordings in AG04: 32, 31, 30) with ≤ 1 false spoken message per hour. Reported: the
look count against one wording (×3), moments caught by true messages, and H1 on each single wording for the same metric.

**Evidence.** Objective labels; P(yes) from the 4B. Disclosed: I read FU19 / FU21's totals before writing this.

**Result (2026-12-05; `k2/results/agent/ag05_ensemble_stream.md`).** AG04's numbers reproduce unchanged.

| Stream (H1, say once) | looks per window | spoken / h | false / h | distinct true omissions | moments (any / true messages) |
|---|---|---|---|---|---|
| wording 1 | 1 | 4.7 | 0.26 | 32 | 7 / 6 |
| wording 2 | 1 | 5.2 | 0.78 | 31 | 9 / 6 |
| wording 3 | 1 | 4.4 | 0.26 | 30 | 7 / 6 |
| mean of the three (FU19) | 3 | 5.0 | 0.52 | 31 | 8 / 6 |

- **Rule: met, at the bar** (31 omissions at 0.52 false / h). But the rule only asked for parity, and parity is what
  it shows: for the agent, the three-wording stream names as many missed steps as one wording (30 to 32), with as many
  moments caught by true messages (6 of 23), at three times the looks. FU19's wording robustness is real at Fusion's
  threshold (S-B2 on FU19: 34 omissions but 1.30 false / h); after the agent's calibration each single wording is
  already within budget. **Proposal to the author:** keep one wording for the agent's stream, given the compute rule
  (memory: report the GPU share with every gain); FU19 only if Fusion needs it for its own reasons.
- Every arm, on every stream, catches at most 7 of the 23 critical moments with a true message. The ceiling here is
  the step log and the look (FU21: confident yeses on look-alike work), not the agent's rule.

### AG04: a speak threshold from costs on a calibrated P(yes) (pre-registered 2026-12-05, before running; CPU)

**Why.** Fusion's FU16 threshold maximises balanced accuracy on the other videos: it treats a false alert and a missed
one as equally bad. The literature (Horvitz 1999, `26a`) sets the threshold from costs instead: speak iff
P(true) > p* = C_FA / (C_FA + C_miss). For a spoken suggestion on the glasses I take C_FA : C_miss = 2 : 1, so
p* = 2/3 (a false spoken hint costs twice a missed minor one; `26a` §(c) 1). This needs a calibrated P(true).

**Design.** CaptainCook4D dev, the 65 raw omission alerts, FU16's keep score (1 − the largest P(yes) that a named parent
was done), wordings 1 / 2 / 3. All arms say each missing step once (AG01's exploratory result: repeats add nothing).
| Id | Speak if | Labels used |
|---|---|---|
| S-B2 | keep score ≥ Fusion's held-out threshold (FU16) | choose the threshold (other videos) |
| H0 | raw keep score ≥ 2/3 | none |
| H1 | **calibrated** P(true) ≥ 2/3; calibration = logistic regression on the logit of the keep score, fitted on the other 13 videos' alerts | calibrate only (other videos); the threshold comes from costs |

**Unit and metrics (fixed now).** A spoken message is true if a step it names has no gold start before it. **Distinct
true omissions** = (video, step) pairs named while still not started; false spoken messages per hour; spoken messages
per hour; critical moments caught. Reported, not tested: the curve of distinct omissions against false per hour over
all keep-score thresholds (the operating curve), and recall at 1, 3 and 6 false per hour.

**Rule (fixed before running).** H1 replaces S-B2 as the agent's speak rule if, under ≥ 2 of 3 wordings, it speaks
≤ 1 false message per hour (the `26a` budget) and names ≥ 90 % of S-B2's distinct true omissions. H0 is reported to
show whether calibration matters.

**Evidence.** Objective labels. P(yes) is the 4B's. Disclosed: I know AG01's results and FU16's thresholds
(0.24 to 0.31 on the keep score), so I expect H0 to speak rarely; H1 was chosen as the test before any H1 number.

**Result (2026-12-05; `k2/results/agent/ag04_cost_threshold.md`).** 3.84 h of video, 23 critical moments.

| Arm | wording 1 | wording 2 | wording 3 |
|---|---|---|---|
| S-B2 Fusion's threshold, say once: distinct omissions / false per h / spoken per h | 34 / 0.78 / 5.7 | 29 / 1.30 / 5.5 | 33 / 0.26 / 5.2 |
| H0 raw keep ≥ 2/3 | 28 / 0.00 / 3.6 | 22 / 0.00 / 2.6 | 21 / 0.00 / 2.1 |
| **H1 calibrated P(true) ≥ 2/3** | **32 / 0.26 / 4.7** | **31 / 0.78 / 5.2** | **30 / 0.26 / 4.4** |
| best on the operating curve at ≤ 1 false / h (reported) | 36 | 32 | 33 |

- **H1 over S-B2: met under 3 of 3 wordings** (94, 107 and 91 % of S-B2's distinct omissions, all within ≤ 1 false
  message per hour; S-B2 itself breaks that budget under wording 2). Critical moments caught are the same (7, 9, 7 of 23
  against 7, 9, 8). H1 sits close to the best point a threshold could reach at that budget (32 to 36).
- **Calibration matters:** the raw keep score at 2/3 is silent too often (21 to 28 omissions, 2 to 4 messages per hour).
  The 4B's P(yes) is not a probability; the calibration (fitted on the other videos) makes the cost threshold meaningful.
- **Status: adopted as the agent's speak rule, provisional.** The margins are small and there are 14 videos, so this
  says H1 is *as good as* Fusion's threshold while meeting a stated budget, not better. Its advantage is that the
  threshold is a stated cost ratio, which the author can change (for example 1 : 1 gives p* = 0.5) without new labels.
  A blind review page of spoken messages for the author is built (method step 4): `k2/results/agent/ag04_review.html`
  (served by `serve_review.py`), the 4 alerts where the two arms disagree under wording 1, sources hidden. All 4 are
  alerts S-B2 speaks and H1 does not: by the dataset 2 are truly skipped steps (16_40) and 2 were done before (22_26,
  22_37). The author's ticks decide whether the trade is acceptable.


Evidence: objective labels; P(yes) from the 4B inside Fusion; calibration fitted on other videos, threshold not fitted.

### AG03: does the light model's boundary score find a pause to speak in? (pre-registered 2026-12-05, before running; GPU ≈ 1.5 h, queued by the K2 session)

**Why.** AG02: K2's words do not mark pauses. FU7 named the light model's boundary score (E15: prediction error of a
1 fps image encoder against the past 2 s, a z-score over the past 60 s) as the remaining candidate. It is cheap
(28 ms a frame on the GPU, 51 ms on a phone-class CPU, E15e), so it could run on the phone in the home test.

**Design.** AG02's design exactly (HD-EPIC P03 and P04, 39 videos, 11.8 h; a suggestion ready every 30 s; longest wait
15 s; free = no narrated action in progress). One change: P3 waits for a boundary of K2's light model (EUPE ViT-B/16 at
1 fps, E15's fixed rule w = 2 s, z = 3, 4 s minimum gap), delivered when the boundary is known (its time + the rule's
1 s look-ahead). Control C3: P3's own waits shuffled within the video. Embeddings: `k2/scripts/agent/ag03_light_pauses.py
embed` (smoke test on the first 120 s of one video first), then `score` on the CPU.

**Rule (fixed before running; AG02's).** P3 is adopted as the agent's pause detector if its free share beats P0 by
≥ 10 points and C3 by ≥ 5 points, both with the bootstrap interval over videos above 0, with a median wait ≤ 10 s.
One encoder and one rule, so no wording repeats; a pass would need a confirmation on P08-free data before adoption is
claimed (CaptainCook4D gold step gaps).

**Evidence.** Objective (HD-EPIC narrations). Nothing is fitted.

**Result (2026-12-05; `k2/results/agent/ag03_light_pauses.md`; GPU in K2's queue_week135, 26 ms per frame).** 39 videos,
1,394 ready times; the rule fires 1.3 times per minute (median per video).

| Policy | free at delivery | coarse breakpoint | median wait |
|---|---|---|---|
| P0 immediately | 19.8 % | 8.8 % | 0 s |
| P3 wait for a light-model boundary | 23.5 % | 9.4 % | 15 s |
| C3 P3's waits shuffled | 19.4 % | 7.9 % | 15 s |

- **Not met.** P3 − P0 +3.7 points [+0.8, +6.2]; P3 − C3 +4.1 [+2.2, +6.4]: the first pause signal with a real effect
  (both intervals above 0, unlike K2's words in AG02), but under the +10 / +5 bars, and the median wait is the 15 s
  cap: the boundary rule is too sparse to find a pause quickly.
- With AG01, AG02 and FU7, the agent still has no usable pause detector. Hints are spoken when ready. The literature's
  other timing advice fits this: Fusion's omission alerts already fire at a step transition (the next step starting),
  which is the coarse breakpoint the literature favours (`26a`, `26b`). A denser boundary rule (lower z) could be fitted
  on P03 and confirmed on P04 as a declared split; I have not done it, since +4 points is a small prize.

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

**Result (2026-12-05; `k2/results/agent/ag02_pauses.md`).** 39 videos, 1,394 ready times. The cook is free (no
narrated action in progress) 22 % of the time on average; speaking at once lands in a free moment 19.8 % of the time.

| Policy | wording 1 | wording 2 | wording 3 | live | median wait |
|---|---|---|---|---|---|
| P0 immediately | 19.8 % | 19.8 % | 19.8 % | 19.8 % | 0 s |
| P1 wait for none / holding | 21.3 % | 21.1 % | 21.7 % | 20.4 % | 7 to 9 s |
| P2 wait for a verb change | 21.5 % | 20.2 % | 21.4 % | 19.8 % | 4 to 5 s |

Differences from P0 are +0.4 to +1.9 points, every interval
crosses 0, and the shuffled-wait controls score the same (19 to 21 %).
- **P1: not met (0 of 3). P2: not met (0 of 3).** Neither K2 signal finds moments when the hands are free; waiting
  by itself does not either. Coarse breakpoints (≤ 5 s after a high-level activity ends) are hit 6 to 9 % of the time
  by every policy.
- With AG01 (step-log segment ends on CaptainCook4D) and FU7 (K2's memory), this is the third null for "a pause from
  K2's words". A breakpoint signal must come from elsewhere: the light model's boundary score (E15), head motion, or
  K1 (deliver at the start of the next expected step, as PrISM-Observer does). Until one passes, suggestions are spoken
  when ready, and the waiting rule is dropped.

Evidence: objective (HD-EPIC narrations). Labels scored fixed rules only.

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

**Correction (2026-12-05, from Fusion's FU21):** the "moments caught" column counts any message in the window, so a
wrong message can catch a moment by timing (two of the moments raw alerts catch in 16_44 are such). Counting true
messages only, raw alerts catch 10 of 23 and the confirmed ones 6 or 7. AG05 onwards uses the corrected count.

## 5. Home pilot, agent side (proposal for the author, 2026-12-05)

The first test: the author (N = 1, later 2 to 3 people) cooks scrambled eggs at home with the Ray-Ban Meta glasses;
the assistant only speaks. Each session lasts about 5 to 10 min, and at the measured rate (AG04: about 5 hints per
hour; HD-EPIC pan checks 1.5 per hour) **an error-free session would usually hear nothing**. So the pilot scripts
mistakes, each one the agent has a path for:

| Session | Scripted event | Agent path | Expected message |
|---|---|---|---|
| A | none (control) | all | silence (any message is false) |
| B | skip "whisk salt and pepper in eggs", go on to cooking | Fusion omission + `policy.omission` (AG04 rule) | "Did you skip whisk salt and pepper…?" |
| C | pour the eggs before the butter has melted (order) | Fusion order alert (same path) | "Did you skip melt butter?" |
| D | leave the eggs on the heat well past the K1 time | `policy.food` pan check (AG09 / AG10) | "The pan has been cooking for N minutes: check it." |

Order of sessions counterbalanced across days; the cook knows mistakes may be scripted but not which session.

**Measures** (from `26b` §(c); objective first):
- per message: heard (a head turn or pause within 5 s, from the glasses' video), acted on (the named step done within
  60 s), time from the scripted mistake to the message;
- false messages (any in A; any not about the scripted event in B to D) and missed scripted events;
- interruption: whether the hands stopped mid-action (from the video), and the cook's rating of "was that a good
  moment?" and annoyance, given while reviewing the video afterwards (not during cooking);
- the sound level at the ear with the extractor hood on (set the voice loudness from it);
- the A/B: a hint with no earcon vs a soft short chime first, within the same person, on sessions B and C;
- raw NASA-TLX after each session.

**What it cannot show:** acceptance rates or effect sizes (N = 1 to 3). It is a check that the pieces work together
and that the messages are heard and not resented, before the formal study.

**Needed from other areas before it can run:** K1's REQUIRES graph as Fusion's task graph for eggs (Fusion), the live
observer at home (K2), and a speech output on the phone (the policy only produces text and an earcon name).

## For the author

### 2026-12-05, first block (Agent session)

**Results, each under its own rule** (CPU replays of saved K2 and Fusion outputs; objective labels):

| Exp. | Question | Rule | Result |
|---|---|---|---|
| AG01 | say each missing step once + 120 s gap; wait for a step-log pause | ≥ 90 % of true messages, no more false; −10 points mid-step | **not met** (0 of 3); the "lost" true messages were repeats: every distinct missed step is still named (34 of 34) with 9 fewer messages |
| AG02 | do K2's action words (none / holding, a verb change) mark moments when the hands are free? | +10 points over speaking at once and +5 over random waits | **not met** (0 of 3): 20 to 22 % free vs 19.8 % |
| AG04 | speak iff calibrated P(true) ≥ 2/3 (a cost ratio, not a fitted threshold) | ≤ 1 false spoken message per hour and ≥ 90 % of Fusion's distinct omissions | **met** (3 of 3): 30 to 32 omissions at 0.26 to 0.78 false per hour; adopted provisionally |
| AG03 | does the light model's boundary score mark free moments? | as AG02 | queued on the GPU (K2's queue_week135) |

**What this means for the home test (audio only).** The agent can already decide *whether* to speak an omission
hint well enough for a budget of about 1 false hint per hour (≈ 5 hints per hour in all), and should say each missing
step only once. It cannot yet decide *when* within a few seconds: nothing in K2 tells when the hands are free, so hints
are spoken as soon as they are ready. Safety alerts (D_t = 2) have no vision sensor; only K1 timers can drive them.

**Decisions for you:**
1. Can the cook answer by voice ("yes", "done", "stop") in the first test? It is the only way to acknowledge or correct
   a spoken hint; without it the agent reads "resolved" only from K2 seeing the step done.
2. The cost ratio for a spoken hint: 2 : 1 (a false hint costs twice a missed minor one, p* = 2/3) is what AG04 used.
   1 : 1 would speak more (p* = 1/2). And the budget: ≤ 1 false hint per hour, ≤ 6 hints per hour in all?
3. Tick the AG04 review page (4 clips, `k2/results/agent/ag04_review.html`).
4. Whether AG01's "say once" should be re-tested on new CaptainCook4D videos with the distinct-omission unit, or taken
   from the literature (repeats are the worst kind of noise) as a design rule.

**Next:** AG03's scoring when the embeddings land; a policy module for the prototype (say once, calibrated cost
threshold, one audio queue where alerts pre-empt hints, K1 timers for D_t = 2), checked by replay against AG04.

### 2026-12-05, later the same day

- **AG05** (rule met at parity): on Fusion's three-wording stream (FU19) the agent names 31 missed steps at 0.52 false
  per hour, the same as one wording (30 to 32) at three times the looks. **Decision for you:** keep one wording for the
  agent's stream (my proposal, for compute), or FU19.
- **Policy module** `k2/scripts/agent/policy.py` for the prototype: say once, calibrated cost threshold, one audio
  channel (alerts pre-empt hints), K1 timers for D_t = 2 (design values, not validated). Its replay matches AG04
  exactly (18 hints on 14 videos).
- **Hints were too long to speak** (up to 12 s). Now one step in ≤ 6 words plus "and N other steps": median 2.9 s.
- Fusion's FU21 corrected my moment count (wrong alerts can land in a window by timing). With true messages only, every
  arm catches 6 or 7 of the 23 critical moments: the limit is the step log and the look, not the agent.
- **Next:** AG03 (the light model's boundaries as pauses) scores as soon as its GPU embeddings finish in K2's queue.

### 2026-12-05, evening

- **Your goal is now a design principle** (Notes/26 §1): proactive, but not a "meat robot". Hints ask, are said once,
  ≈ 5 per hour, never dictate steps. Fusion made its alerts branch-aware (FU28); steps hidden by compound K1 steps are
  held until K1 is split into single actions (your own preference from 2026-10-23; a K1 version change, so a proposal).
- AG06 to AG10: the step log cannot drive timers; K2's "food in the pan" state can start one (AG09, met) but outlives
  cooking (AG10), so the long-cooking message is a gentle check, not an alarm.
- Audio design from `26b`: no sound before a hint (chime as the pilot A/B), an urgency earcon for alarms, hints ≤ 9
  words (median 2.5 s).
- **Proposals for the study (`26c`), your decision:** (1) add a *directive* condition, a step-by-step voice guide, as
  the reverse-centaur baseline beside the reactive one; (2) **optional**, since your notes say the premise is to be
  defended, not proved long-term: errors when cooking unassisted a week later (about 34 cooks for a medium paired
  effect);
  (3) in the pilot: sessions without, with, then without the agent, autonomy items (TENS-Task), a 0 to 3 "who was in
  control" rating, and the share of hints followed when right and ignored when wrong.
- AG03 (the light model's pauses): not met; +4 points over random waits (interval above 0) but under the bar, and
  slow (15 s waits). Hints stay spoken when ready.
- Read your Obsidian `Thesis/Ideas.md` (read only). It defines the human-centaur problem as **agency decay**, so
  Notes/26 §1 now uses your definition, and the one-week retention outcome is optional (you wrote the premise is to be
  defended, not proved long-term). From the same note, the policy now treats the cook's action as the reply to a hint
  and fades hints per step as the cook shows competence (design only; no data to validate it yet).

