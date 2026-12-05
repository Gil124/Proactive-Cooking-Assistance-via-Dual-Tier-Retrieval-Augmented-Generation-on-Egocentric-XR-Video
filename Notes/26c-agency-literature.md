# 26c. Literature: proactive without making the cook a "meat robot"

Third review behind `26-agent-intervention.md` §1 (Agent session, 2026-12-05; web and a copy of the Zotero library), after the author's goal: proactive, but the cook keeps the decisions and the skill.


Research note, 2026-12-05. Scope: the cooking agent speaks unasked (audio only, Ray-Ban Meta, local models) but the cook must keep
the decisions and the skill. Every claim carries **[V]** (checked in the source now: full text, or the publisher / arXiv / PMC
abstract page) or **[U]** (from search summaries, secondary sources or memory; check before citing). Reference numbers [Rn] point
to section (d). Nothing here was run; no repo file was edited. Zotero was read from a copy (`zotero_copy3.sqlite`).

## (a) Findings per topic

### 1. Centaur, reverse centaur, meat puppet

- **Reverse centaur, definition.** Doctorow (Pluralistic, 26 Nov 2024, "Bossware is unfair (in the legal sense, too)"):
  "Automation theorists call a human augmented by a machine a 'centaur'"; "A 'reverse centaur' is a machine augmented by a
  human" **[V]** [R1]. Restated in "Reverse centaurs are the answer to the AI paradox" (11 Sep 2025): "A reverse centaur is a
  machine that uses a human being as its assistant" **[V]** [R2]. Book: *The Reverse Centaur's Guide to Life After AI* (Verso,
  2026), with the "machine head on a human body ... squishy meat appendage" wording quoted in coverage **[U]** [R3]. His
  running examples are workers paced and watched by software (Amazon drivers and warehouse workers); he also uses Dan Davies'
  "accountability sink" for a human kept to take the blame for the machine **[U]** (search summaries).
- **Origin.** Doctorow himself attributes "centaur" to automation theorists **[V]** [R1]. I found no earlier coinage of
  "reverse centaur" than his use; the first date of his use was not established (2024 is the earliest post I checked) **[U]**.
  Critics note the term is harder to explain than "enshittification" **[U]**.
- **Centaur (Kasparov).** In "The Chess Master and the Computer" (NYRB, 11 Feb 2010) Kasparov describes the 2005 Playchess.com
  "freestyle" tournament won by "a pair of amateur American chess players using three computers at the same time", and
  concludes: "Weak human + machine + better process was superior to a strong computer alone and, more remarkably, superior to a
  strong human + machine + inferior process." **[V]** [R4]. The point for us: the value is in the *process* of the
  partnership, and the human leads it.
- **Centaur Evaluations** (Haupt and Brynjolfsson, ICML 2025 position track; already PIC [12], in Zotero): ML should
  "increasingly use centaur evaluations, in which humans and AI jointly solve tasks", which "refocus machine learning
  development toward human augmentation instead of human replacement" and allow "direct evaluation of human-centered
  desiderata, such as interpretability and helpfulness" **[V]** [R5]. PIC [27] (Saghafian and Idan, "human-algorithm
  centaur", HDSR 2024) is already in the bibliography; not re-checked now **[U]** [R6].
- **Human as actuator, in the automation literature.** Bainbridge's "Ironies of automation" (Automatica 1983): automating most
  of the work leaves the operator the residual tasks and monitoring, and operators no longer practise the skills they need when
  automation fails **[U]** [R7]. Algorithmic management reviews describe six control mechanisms ("recommending, restricting,
  recording, rating, replacing, rewarding") **[U]** [R8]; Delfanti calls the Amazon warehouse "augmented despotism" **[U]** [R9].

### 2. Voice-directed work (the cautionary case)

- **Direct evidence is thin.** I found one peer-reviewed measurement of autonomy under pick-by-voice: Cragg and Loske (IFAC
  2019), 20 pickers at a German food retailer, 10 pick-by-voice vs 10 pick-by-terminal; terminal users reported higher work
  autonomy; the authors recommend reducing "the isolation" voice picking creates **[V]** (abstract via Semantic Scholar) [R10].
  N = 20, cross-sectional, so weak.
- **Pace and monitoring.** Voice picking is described as directing staff while using its data to monitor workers and set the
  pace **[U]** (secondary, citing Matopoulos 2011). The Berkeley Labor Center report expects warehouse technology to bring
  work intensification, especially in each-picking **[U]** [R11].
- **Efficiency is not clearly better.** One cited 12-person comparison found the voice system the slowest picking method
  **[U]** (a study cited inside [R12]; [R12] itself tests only paper, light and point picking **[V]**).
- **Not found:** no peer-reviewed study measuring deskilling, stress or error under pick-by-voice specifically. Vendor claims
  (fewer errors, +45 % productivity) are unsourced. So the warehouse is a *framing* case (Doctorow's), not measured evidence;
  say so in the thesis.

### 3. Deskilling, complacency and guidance systems

- **GPS and spatial memory.** Dahmani and Bohbot (Sci Rep 10:6310, 2020): 50 young drivers; more lifetime GPS use went with
  worse spatial memory when navigating *without* GPS (r = -0.22 for strategy use and map drawing); in 13 retested after
  3.23 ± 0.50 years, more GPS use predicted a steeper decline (r = -0.68 and -0.52); self-rated sense of direction did not
  predict GPS use (r = 0.07), arguing against reverse causation. Correlational, small longitudinal sample, unplanned follow-up
  **[V]** [R13].
- **Turn-by-turn vs map vs being shown.** Ishikawa, Fujiwara, Imai and Okabe (J Env Psych 28(1), 2008): 66 walkers; GPS users
  (22) stopped more, walked further and slower than map users (23), and drew less accurate route sketches; people walked
  through the routes first (21) did best **[U]** (BPS digest and a 2024 review, not the paper) [R14].
- **AR step-by-step instructions and understanding.** Zhang, Yan and Suzuki (CHI 2025; PIC [5], in Zotero): within-subject,
  16 participants, coffee-making and circuit tasks; reflective prompts in AR instructions "significantly improved objective
  task understanding" and led to more proactive information seeking **[V]** (abstract) [R15]. Implies plain step-following
  leaves understanding behind.
- **AR vs paper for retention.** Mixed; few studies test retention after the aid is removed; a 2026 review says AR improves
  time and confidence more reliably than knowledge **[U]** (search summaries).
- **Level of automation and awareness.** Endsley and Kiris (Hum Factors 1995): full automation of a navigation task gave
  lower situation awareness and slower decisions after failure than intermediate levels **[U]** [R16].
- **Automation and sense of agency.** Berberian et al. (PLoS ONE 2012): 13 participants, four autopilot levels; intentional
  binding weakened and explicit judgement of causality "decreased monotonically with the level of automation"; implicit and
  explicit measures correlated (mean r = -0.84) **[V]** [R17].
- **Complacency and automation bias.** Parasuraman and Manzey (Hum Factors 2010): both are attentional; automation bias occurs
  in novices and experts and "cannot be prevented by training or instructions" **[U]** [R18]. Skitka, Mosier and Burdick
  (IJHCS 1999): omission errors (miss what the aid did not flag) and commission errors (follow a wrong prompt) **[U]** [R19].
  Directly relevant: a cook who relies on the agent may stop checking for omissions the agent misses (K2 misses ~60 % of
  takes/puts).
- **Over-reliance in AI decisions.** Buçinca, Malaya and Gajos (CSCW 2021, N = 199): cognitive forcing (making people think
  first) cut over-reliance, but the most effective designs were liked least **[U]** [R20].

### 4. Autonomy-supportive design

- **SDT in technology (METUX).** Peters, Calvo and Ryan (Front Psychol 9:797, 2018): needs for autonomy, competence,
  relatedness across spheres (adoption, interface, task, behaviour, life, society). Autonomy is "willingness, endorsement or
  volition in acting" and "should not be confused with merely doing things independently or being in control"; "devices that
  offer options and choices over use" enhance autonomy. Introduces ACTA, TENS-Interface (adapted from PENS), TENS-Task,
  TENS-Life **[V]** [R21]. Revised and validated (satisfaction and frustration) by Burnell, Peters, Ryan and Calvo (Front
  Psychol 2023, 1 521 participants) **[U]** [R22].
- **What controlling language is, measured.** Reeve and Jang (J Educ Psychol 98(1), 2006): 72 teacher-student pairs, coded
  video. Negatively correlated with student-perceived autonomy: "uttering directives and commands", "introjecting should/got
  to statements", "directly telling the student a right answer instead of allowing the student time and opportunity to
  discover it", "using controlling questions", "monopolizing the learning materials". Positively: listening, "creating time
  for independent work", giving opportunities to talk, "praising signs of improvement and mastery" **[V]** [R23]. Correlational,
  lab, 10-minute episode.
- **Messages at scale.** Legate et al. (PNAS 2022, preregistered, N = 25 718, 89 countries): an autonomy-supportive message
  lowered defiance vs a controlling one; the controlling message raised controlled motivation (shame, guilt) vs no message;
  neither changed intentions **[U]** [R24]. Smaller "should vs could" trials found null effects (Altendorf et al. 2019,
  N = 521) **[U]** [R25]. So: wording effects on behaviour are small; the cost of controlling wording is in how it feels.
- **Informational vs controlling feedback.** Deci, Koestner and Ryan (Psychol Bull 1999, 128 studies): expected tangible
  rewards undermine intrinsic motivation; positive verbal feedback tends to enhance it, unless given controllingly **[U]**
  [R26]. Ryan, Mims and Koestner (JPSP 1983): the salience of the controlling vs informational aspect mediates the effect
  **[U]** [R27].
- **Types and levels of automation.** Parasuraman, Sheridan and Wickens (IEEE SMC-A 30(3), 2000): four types (information
  acquisition, analysis, decision selection, action implementation), each automated to a level; human performance
  consequences are the primary criterion **[U]** [R28]. Our agent should sit high on *acquisition/analysis* (it sees what the
  cook cannot: time since the pour, a step not seen) and low on *decision selection*.
- **Mixed initiative.** Horvitz (CHI 1999; T126, in Zotero): act only when expected utility beats not acting; scale precision
  of the action to uncertainty; let the user refine or dismiss (already in Notes/26a) **[V]** per Notes/26a.
- **Proactivity costs agency.** Chen et al. (CHI 2025, N = 65): proactive programming assistants raised tasks completed by
  12 to 18 %, but the high-frequency variant (5 s delay, 5 suggestions) was preferred over baseline by 47 % vs 90 % for the
  normal one; participants asked for opt-in and adjustable frequency; one: "I don't want constant suggestions" **[V]** [R29].
  Harari and Amir (arXiv 2025, N = 761 and 571, vignettes): anticipatory AI help raised self-threat and lowered willingness to
  accept help **[V]** (abstract) [R30]. Yin et al. (CHI 2026, Wizard-of-Oz writing): "a trade-off between AI involvement and
  perceived human agency", softened when the AI inspired rather than completed **[V]** [R31].
- **Scaffolding and fading.** Wood, Bruner and Ross (1976) introduced scaffolding: temporary support tuned to the learner
  **[U]** [R32]. Expertise reversal (Kalyuga et al., Educ Psychol 2003): guidance that helps novices can hurt experts **[U]**
  [R33]. Adaptive cue fading in VR piano (Hsieh et al., CHI 2026, N = 30): better unguided retention than fixed cues,
  immediately and after 10 min **[V]** (abstract) [R34]. CPR training with stage-adaptive fading (Dong et al., UIST 2026,
  N = 60): fixed support better at once, fading better at 30 days **[U]** (results from a search summary; abstract checked) [R35].
  An AR networking study found fading reduced errors but no retention difference **[U]**.

### 5. Cooking specifically

- **Agency and proactivity in a kitchen assistant.** Weber et al. (DIS 2023): observation study (10) then Wizard-of-Oz (10);
  users classed by cooking competence and need for autonomy; reports how proactivity affects human agency **[V]** (abstract)
  [R36]. Secondary sources say creative experts want an assistant that leaves decisions to them yet catches errors early
  **[U]**.
- **Cooks improvise.** Barquero et al. (DIS 2024): contextual inquiry, 8 home cooks; "6 out of 8 participants did not have a
  Dutch oven and resorted to using a pan as a substitute"; "Most participants ... had to improvise"; they deviated from
  recommended cutting technique "to employ their known practices"; cites the expertise reversal effect as a design concern
  **[V]** [R37].
- **Skill-mastery claims are untested.** panavi (Uriu et al., CHI 2012) aims to let home cooks "master professional culinary
  arts", but its study is 4 beginner/intermediate users, qualitative, explicitly not quantitative **[V]** [R38]. Other
  cooking assistants I found (Vid2Coach, voice recipe studies, MR cooking assistant) evaluate task help, not retention **[U]**.
- **Gap.** I found **no** cooking-assistant study that removes the assistant and measures retained skill or dependence. This is
  a contribution opening for the thesis (and fits Centaur Evaluations).

### 6. How to measure

- **Need satisfaction.** TENS-Task and TENS-Interface (METUX; satisfaction and frustration in the 2023 version) **[V]** that
  they exist [R21], **[U]** for item details [R22]. PENS (Ryan, Rigby and Przybylski 2006, 21 items, autonomy and competence
  subscales) **[U]** [R39]. BPNSFS (Chen et al. 2015, satisfaction and frustration of each need; general, not task-bound)
  **[U]** [R40].
- **Sense of agency.** Explicit single rating per session (Berberian used 0 to 3 causality judgements) **[V]** [R17]; the Sense
  of Agency Scale (Tapal et al. 2017, positive and negative agency, trait-like) **[U]** [R41]; review of agency in HCI
  (Limerick, Coyle and Moore 2014) **[U]** [R42]. Intentional binding needs a lab timing task: not practical at home.
- **Reliance.** Appropriateness of Reliance (Schemmer et al., IUI 2023): relative AI reliance (follow correct advice) and
  relative self-reliance (override wrong advice) **[U]** [R43]. Over-reliance = following wrong advice; Buçinca et al. compare
  against a no-AI baseline **[U]** [R20].
- **Skill retention.** The model is "remove the aid, test performance": Dahmani (navigate without GPS) **[V]**, piano retention
  without the ghost hand **[V]**, CPR at 30 days **[U]**. Cooking self-efficacy: Lavelle et al. (IJBNPA 2017) cooking skills
  (14 items) and food skills (19 items) confidence measures **[U]** [R44].

## (b) Design rules for the agent

Strength: **S** = direct experimental evidence in a close setting; **M** = solid evidence in another domain; **W** = small,
qualitative or correlational; **I** = my inference from the above (needs the pilot).

| # | Rule | Concretely (audio only) | Evidence | Strength |
|---|---|---|---|---|
| 1 | **State what you saw; leave the decision.** | "The eggs have been in for six minutes." / "I didn't see the salt go in." Never "Take the pan off now." | Reeve and Jang: directives and should-statements go with lower autonomy [R23]; Legate: controlling wording raises defiance and controlled motivation [R24]; nulls for small wording swaps [R25] | M (wording transfer to a kitchen is untested) |
| 2 | **No next-step dictation, no pacing.** The agent never says what to do next unless asked. | No "Now chop the onion." No step counter, no timers it starts on its own except a K1 safety timer. | Pick-by-voice lower autonomy [R10]; turn-by-turn guidance leaves less route knowledge [R13, R14]; agency falls with automation level [R17]; out-of-the-loop [R16]; Bainbridge [R7] | M by analogy, W for voice picking itself |
| 3 | **Automate seeing, not deciding.** | High on acquisition/analysis (time since an event, a step not observed), low on decision selection. Safety (`D_t = 2`) is the one place for a short direct phrase ("The butter is smoking."), still a statement. | Parasuraman et al. types [R28]; Horvitz [T126] | M (framework) |
| 4 | **Ask, don't tell, for omissions.** | "Did the salt go in?" A question invites the cook to check; it also hedges the agent's 49 to 84 % precision. | Reflective prompts improve understanding [R15]; telling the answer before the learner had time is controlling [R23]; cognitive forcing cuts over-reliance but annoys [R20] | M |
| 5 | **Give the cook time first.** For a non-urgent omission, wait until the last moment the step can still be recovered (the K1 deadline), not the first moment it is detected. | Keeps the chance for the cook to notice on their own. Conflicts with "timeliness" scoring: score against the recover-by deadline. | "Creating time for independent work" (+), "telling the answer before ... time" (-) [R23]; out-of-the-loop [R16] | I (W support) |
| 6 | **Sparse, and say it once.** | Keep the AG04 / AG09 rates (about 5 hints and 1.5 pan checks per hour); no repeats; silence after a hint means the cook decided. | High-frequency proactive variant preferred by 47 % vs 90 % [R29]; anticipatory help raises self-threat [R30]; false-alarm-prone aids hurt more [T128] | M |
| 7 | **A deliberate deviation is a choice, not an error.** | If the cook skips or swaps a step that K1 marks as a preference point or optional, say nothing. Otherwise ask once ("Skipping the butter?"); any answer or silence closes it; log it as the cook's preference for later sessions. | Cooks improvise and substitute routinely [R37]; creative experts want restraint [R36, U]; controlling wording raises defiance [R24] | W |
| 8 | **Fade across sessions.** | Per cook and recipe, raise the bar for low-severity hints when the cook handled that moment unaided in earlier sessions; stop pan-check reminders for a dish the cook has done well N times. Never fade safety alerts. | Scaffolding [R32]; expertise reversal [R33]; adaptive cue fading improves unaided retention [R34, R35] | M for learning tasks, I for cooking |
| 9 | **The cook sets the talkativeness.** | One setting before the session (quiet / normal / teach me); speech input is out of scope, so it is a phone or pre-session choice. | "Options and choices over use" support autonomy [R21]; users asked for opt-in and adjustable frequency [R29] | M |
| 10 | **Never say:** commands outside safety ("stir now"), "you should / must / need to", evaluations of the person ("good job", "wrong"), repeated reminders, unasked explanations of technique, scores or counts of the cook's mistakes. | A plain note on progress is fine if asked ("that went the same as last time"). | Directives, should-statements, controlling praise [R23, R26, R27]; reactance [R24] | M |
| 11 | **Give a short reason with safety alerts.** | "The butter is smoking: it burns soon." Reason, not order. | Giving a rationale is commonly listed as autonomy support in SDT teaching work **[U]** (not checked in [R23]) | W |
| 12 | **Do not become the cook's checker.** | Tell the cook what the agent cannot see ("I can't see the pot from here"), so absence of a hint is not read as "all fine". | Omission errors under automation bias [R19]; complacency [R18]; K2 misses most takes/puts | M (aviation), I here |

## (c) How to measure agency, autonomy and over-reliance

### Home pilot (N = 1 to 3; descriptive only)

Design: per cook, an **A-B-A-probe** sequence on one recipe (or matched recipes): A = no agent (recording only), B = agent on
(2 to 4 sessions), A = no agent again, then a **probe** a week later with the agent silent but logging. With N = 1 to 3 no test
statistic is meaningful: report per-session values side by side. If the author is a participant, say so: they know the
system and can game it.

| What | How | Objective or self-report |
|---|---|---|
| Directiveness | spoken messages per hour; share that are imperatives, questions, statements (from the agent log) | objective |
| Compliance and appropriate reliance | for each hint, did the cook act within 30 s? Split by hint true / false against the author's labels: follow-when-true (AI reliance), ignore-when-false (self-reliance) after Schemmer et al. [R43] | objective (labels by the author) |
| Dependence | in the A and probe sessions, omissions, burnt or late items, and "waiting" episodes (cook idle and looking around before a step, from video) vs the first A session | objective counts, waiting is judged |
| Perceived autonomy and competence | after each session, TENS-Task autonomy and competence items (satisfaction and frustration), plus one item "Who made the decisions while cooking? (me ... the assistant)" on 1 to 7 | self-report |
| Explicit agency | one 0 to 3 rating "How much were you in control of the cooking?" (as in [R17]) | self-report |
| Annoyance and load | NASA-TLX (raw) or a single annoyance item | self-report |
| Interview (10 min) | Did you wait for it? Did it feel like being told? Any step you skipped on purpose, and how did it react? | qualitative |

### Formal study (later)

- **Conditions (within-subject, counterbalanced, or between if learning carries over):** (A) no assistant; (B) the thesis agent
  (proactive, informative, sparse); (C) a **directive** voice guide that speaks every step and every correction as a command
  (the reverse-centaur baseline, as in pick-by-voice); optionally (D) reactive only. B vs C is the claim; B vs A shows help.
- **Outcomes:** task errors and omissions against labels (CaptainCook4D-style error categories); TENS-Task / TENS-Interface
  (2023 version) and BPNSFS short form; explicit agency rating; NASA-TLX; appropriate reliance (both rates); hint precision
  and directiveness from logs.
- **Retention and transfer (the centaur test):** one week later, cook the same recipe **unassisted** (retention) and a related
  recipe unassisted (transfer); count errors, omissions, timing. Lavelle cooking confidence pre and post [R44].
- **Pre-register** the primary outcome (unassisted error count at one week, B vs C) and the rule. Rough size: a paired
  medium effect (d = 0.5, alpha 0.05, power 0.8) needs about 34 cooks; a between-subjects design needs about 64 per arm.
  Use per-participant bootstrap intervals as in K2.

## (d) References

Zotero: checked by title and creator in the copy. T / PIC: from `Notes/07-bibliography.md`. URLs only where seen.

| # | Title | Authors | Year | Venue | URL | V/U | T / PIC | Zotero |
|---|---|---|---|---|---|---|---|---|
| R1 | Bossware is unfair (in the legal sense, too) | C. Doctorow | 2024 | Pluralistic (blog), 26 Nov | https://pluralistic.net/?p=9847 | V | none | no |
| R2 | Reverse centaurs are the answer to the AI paradox | C. Doctorow | 2025 | Pluralistic, 11 Sep | https://pluralistic.net/?p=11592 | V | none | no |
| R3 | The Reverse Centaur's Guide to Life After AI | C. Doctorow | 2026 | Verso (book) | https://www.versobooks.com/products/3584-the-reverse-centaur-s-guide-to-life-after-ai | U | none | no |
| R4 | The Chess Master and the Computer | G. Kasparov | 2010 | New York Review of Books, 11 Feb | https://www.nybooks.com/articles/2010/02/11/the-chess-master-and-the-computer/ (read via https://web.mit.edu/6.034/wwwbob/kasparov-article.pdf) | V | none | no |
| R5 | Position: AI Should Not Be An Imitation Game: Centaur Evaluations | A. Haupt, E. Brynjolfsson | 2025 | ICML (PMLR 267: 81526 to 81541) | https://proceedings.mlr.press/v267/haupt25a.html | V | PIC [12] | yes |
| R6 | Effective generative AI: The human-algorithm centaur | S. Saghafian, L. Idan | 2024 | Harvard Data Science Review | (in Notes/07) | U | PIC [27] | no (title not found) |
| R7 | Ironies of automation | L. Bainbridge | 1983 | Automatica 19(6): 775 to 779 | https://en.wikipedia.org/wiki/Ironies_of_Automation | U | none | no |
| R8 | Algorithms at work: The new contested terrain of control | K. C. Kellogg, M. A. Valentine, A. Christin | 2020 | Academy of Management Annals 14(1): 366 to 410 | https://par.nsf.gov/biblio/10195395 | U | none | no |
| R9 | Machinic dispossession and augmented despotism: Digital work in an Amazon warehouse | A. Delfanti | 2021 | New Media & Society | doi 10.1177/1461444819891613 (not opened) | U | none | no |
| R10 | Perceived work autonomy in order picking systems: An empirical analysis | T. Cragg, D. Loske | 2019 | IFAC-PapersOnLine 52(13) | https://www.sciencedirect.com/science/article/pii/S2405896319314582 | V (abstract) | none | no |
| R11 | The Future of Warehouse Work: Technological Change in the U.S. Logistics Industry | B. Gutelius, N. Theodore | 2019 | UC Berkeley Labor Center report | https://laborcenter.berkeley.edu/future-of-warehouse-work | U | none | no |
| R12 | Comparative Study of Selected Order-Picking Methods: Efficiency, Ergonomics, and Adaptation Rate of New Employees | M. Łopuszyński, K. Janusz, D. Karwat | 2025 | Sensors | https://pmc.ncbi.nlm.nih.gov/articles/PMC11820792/ | V (does not test voice) | none | no |
| R13 | Habitual use of GPS negatively impacts spatial memory during self-guided navigation | L. Dahmani, V. D. Bohbot | 2020 | Scientific Reports 10: 6310 | https://pmc.ncbi.nlm.nih.gov/articles/PMC7156656/ | V | none | no |
| R14 | Wayfinding with a GPS-based mobile navigation system: A comparison with maps and direct experience | T. Ishikawa, H. Fujiwara, O. Imai, A. Okabe | 2008 | J. Environmental Psychology 28(1): 74 to 82 | doi 10.1016/j.jenvp.2007.09.002 | U | none | no |
| R15 | From Following to Understanding: Investigating the Role of Reflective Prompts in AR-Guided Tasks to Promote Task Understanding | N. Zhang, Y. Yan, R. Suzuki | 2025 | CHI | https://arxiv.org/abs/2501.13258 | V (abstract) | PIC [5] | yes |
| R16 | The out-of-the-loop performance problem and level of control in automation | M. R. Endsley, E. O. Kiris | 1995 | Human Factors 37(2): 381 to 394 | doi 10.1518/001872095779064555 | U | none | no |
| R17 | Automation technology and sense of control: a window on human agency | B. Berberian, J.-C. Sarrazin, P. Le Blaye, P. Haggard | 2012 | PLoS ONE 7(3): e34075 | https://pmc.ncbi.nlm.nih.gov/articles/PMC3316600 | V | none | no |
| R18 | Complacency and bias in human use of automation: an attentional integration | R. Parasuraman, D. H. Manzey | 2010 | Human Factors 52(3): 381 to 410 | https://pubmed.ncbi.nlm.nih.gov/21077562/ | U | none | no |
| R19 | Does automation bias decision-making? | L. J. Skitka, K. L. Mosier, M. Burdick | 1999 | Int. J. Human-Computer Studies | doi 10.1006/ijhc.1999.0252 | U | none | no |
| R20 | To Trust or to Think: Cognitive Forcing Functions Can Reduce Overreliance on AI in AI-assisted Decision-making | Z. Buçinca, M. B. Malaya, K. Z. Gajos | 2021 | PACM HCI (CSCW1) | https://arxiv.org/abs/2102.09692 | U | none | no |
| R21 | Designing for Motivation, Engagement and Wellbeing in Digital Experience | D. Peters, R. A. Calvo, R. M. Ryan | 2018 | Frontiers in Psychology 9: 797 | https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2018.00797/full | V | none | no |
| R22 | "Technology evaluations are associated with psychological need satisfaction ..." (METUX scale validation; full title not checked) | Burnell, D. Peters, R. M. Ryan, R. A. Calvo | 2023 | Frontiers in Psychology | https://dx.doi.org/10.3389/fpsyg.2023.1092288 | U | none | no |
| R23 | What teachers say and do to support students' autonomy during a learning activity | J. Reeve, H. Jang | 2006 | J. Educational Psychology 98(1): 209 to 218 | https://selfdeterminationtheory.org/wp-content/uploads/2014/04/2006_ReeveJang_JEP.pdf | V | none | no |
| R24 | A global experiment on motivating social distancing during the COVID-19 pandemic | N. Legate et al. | 2022 | PNAS | https://pubmed.ncbi.nlm.nih.gov/35622891/ | U | none | no |
| R25 | "Should or could? Testing the use of autonomy-supportive language ..." (alcohol reduction messages; full title and venue not checked) | Altendorf et al. | 2019 | not checked | https://cris.maastrichtuniversity.nl/en/publications/should-or-could-testing-the-use-of-autonomy-supportive-language-a/ | U | none | no |
| R26 | A meta-analytic review of experiments examining the effects of extrinsic rewards on intrinsic motivation | E. L. Deci, R. Koestner, R. M. Ryan | 1999 | Psychological Bulletin | https://pubmed.ncbi.nlm.nih.gov/10589297/ | U | none | no |
| R27 | Relation of reward contingency and interpersonal context to intrinsic motivation: A review and test using cognitive evaluation theory | R. M. Ryan, V. Mims, R. Koestner | 1983 | JPSP 45(4) | (not opened) | U | none | no |
| R28 | A model for types and levels of human interaction with automation | R. Parasuraman, T. B. Sheridan, C. D. Wickens | 2000 | IEEE Trans. SMC-A 30(3): 286 to 297 | doi 10.1109/3468.844354 | U | none | no (Wickens in Zotero only via T128/T129) |
| R29 | Need Help? Designing Proactive AI Assistants for Programming | V. Chen, A. Zhu, S. Zhao, H. Mozannar, D. Sontag, A. Talwalkar | 2025 | CHI | https://arxiv.org/abs/2410.04596 | V | none | no |
| R30 | Proactive AI Adoption can be Threatening: When Help Backfires | D. Harari, O. Amir | 2025 | arXiv:2509.09309 | https://arxiv.org/abs/2509.09309 | V (abstract) | none | no |
| R31 | Proactive AI as a Catalyst for Creativity? Balancing Human Agency and AI Contribution in Collaborative Story Writing | Y. Yin, M. Wu, R. Huang, X. Tong, J. Zhou, C. Yu, Y. Shi | 2026 | CHI | doi 10.1145/3772318.3790848 | V (abstract) | none | no |
| R32 | The role of tutoring in problem solving | D. Wood, J. S. Bruner, G. Ross | 1976 | J. Child Psychology and Psychiatry 17(2): 89 to 100 | https://pubmed.ncbi.nlm.nih.gov/932126/ | U | none | no |
| R33 | The expertise reversal effect | S. Kalyuga, P. Ayres, P. Chandler, J. Sweller | 2003 | Educational Psychologist 38(1): 23 to 31 | (not opened) | U | none | no |
| R34 | Skill-Adaptive Ghost Instructors: Enhancing Retention and Reducing Over-Reliance in VR Piano Learning | T.-H. Hsieh, C. M. S. Visser, E. Eisemann, R. Marroquim | 2026 | CHI | https://arxiv.org/abs/2603.06253 | V (abstract) | none | no |
| R35 | From Scaffolding to Internalization: Enhancing CPR Training with In-Situ Visualization and Kinesthetic Feedback | J. Dong, S. Zhang, Y. Ming, J. Zhang, Y. Zhang, Q. Li | 2026 | UIST | https://arxiv.org/abs/2608.08729 | V (abstract), U (30-day result) | none | no |
| R36 | Designing an Interaction Concept for Assisted Cooking in Smart Kitchens: Focus on Human Agency, Proactivity, and Multimodality | J. Weber, M. Esau-Held, M. R. G. Schiller, E. M. Thaden, D. Manstetten, G. Stevens | 2023 | DIS (pp. 1128 to 1144) | doi 10.1145/3563657.3595975 | V (abstract) | none | no |
| R37 | Understanding User Needs for Task Guidance Systems Through the Lens of Cooking | A. Barquero, R. L. Calvo, D. A. Delgado, I. Wang, L. Anthony, J. Ruiz | 2024 | DIS | https://www.ruizlab.org/wp-content/uploads/2024/10/3643834.3661611.pdf | V | none | no |
| R38 | panavi: Recipe Medium with a Sensors-Embedded Pan for Domestic Users to Master Professional Culinary Arts | D. Uriu, M. Namai, S. Tokuhisa, R. Kashiwagi, M. Inami, N. Okude | 2012 | CHI | https://star.rcast.u-tokyo.ac.jp/old/content/files/pdf/conference/full_paper/17.%20panavi.pdf | V | none | no |
| R39 | The motivational pull of video games: A self-determination theory approach | R. M. Ryan, C. S. Rigby, A. Przybylski | 2006 | Motivation and Emotion | doi 10.1007/s11031-006-9051-8 | U | none | no |
| R40 | Basic psychological need satisfaction, need frustration, and need strength across four cultures | B. Chen, M. Vansteenkiste, W. Beyers et al. | 2015 | Motivation and Emotion 39(2): 216 to 236 | doi 10.1007/s11031-014-9450-1 | U | none | no |
| R41 | The Sense of Agency Scale: A measure of consciously perceived control over one's mind, body, and the immediate environment | A. Tapal, E. Oren, R. Dar, B. Eitam | 2017 | Frontiers in Psychology 8: 1552 | https://www.frontiersin.org/articles/10.3389/fpsyg.2017.01552/full | U | none | no |
| R42 | The experience of agency in human-computer interactions: a review | H. Limerick, D. Coyle, J. W. Moore | 2014 | Frontiers in Human Neuroscience 8: 643 | https://www.frontiersin.org/articles/10.3389/fnhum.2014.00643 | U | none | no |
| R43 | Appropriate Reliance on AI Advice: Conceptualization and the Effect of Explanations | M. Schemmer, N. Kühl, C. Benz, A. Bartos, G. Satzger | 2023 | IUI | https://arxiv.org/abs/2302.02187 | U | none | no |
| R44 | The development and validation of measures to assess cooking skills and food skills | F. Lavelle et al. | 2017 | IJBNPA 14: 118 | https://pmc.ncbi.nlm.nih.gov/articles/PMC5581465 | U | none | no |
| (bib) | Principles of mixed-initiative user interfaces | E. Horvitz | 1999 | CHI | (in Notes/07) | V per Notes/26a | T126 | yes |
| (bib) | On the independence of compliance and reliance: Are automation false alarms worse than misses? | S. R. Dixon, C. D. Wickens, J. S. McCarley | 2007 | Human Factors 49(4) | (in Notes/07) | U | T128 | yes |
| (bib) | The benefits of imperfect diagnostic automation: a synthesis of the literature | C. D. Wickens, S. R. Dixon | 2007 | Theoretical Issues in Ergonomics Science 8(3) | (in Notes/07) | U | T129 | yes |

**Gaps to state plainly in the thesis:** no measured study of deskilling under pick-by-voice; no cooking-assistant study with an
unassisted retention test; wording effects on behaviour are small and inconsistent, so the case for informational wording rests
on felt autonomy, not on outcomes.

**Suggested additions** (author decides): R5 and R15 are already in Zotero and the bibliography; the highest-value new items are
R13, R17, R23, R29, R36, R37 (all [V]) and R21. None was added to Zotero or the repo.
