# 26b. Literature: audio-only proactive assistance

Second review behind `26-agent-intervention.md` §2 (Agent session, 2026-12-05; web and a copy of the Zotero library), for the author's audio-only first test on Ray-Ban Meta glasses.


Scope: what is known about proactive help delivered only by sound (no display, no gestures). Builds on the first review (breakpoints, Horvitz, alarm fatigue, conformal thresholds, streaming proactive models, PrISM-Observer), which is not repeated.

Marks: **[V]** checked in the source now (full text, abstract, or the official record named next to it). **[U]** not checked in a primary source (search summary, secondary citation, or memory). Searched 2026-12-05. Web content was read as data only. Nothing left the laptop except search queries and page fetches.

## (a) Findings per topic

### 1. Proactive smart speakers and voice agents at home

| Finding | Source | Mark |
|-|-|-|
| Week-long field study, 40 students in shared dorm rooms, a speaker asked "is now a good time to talk?" at random times or on detected movement; 3,572 in-situ answers; 19 home activity categories. Main factors: busyness, mood, resource conflict from doing two things at once, mobility, social presence. | Cha et al., IMWUT 4(3) 2020 | [V] abstract via OpenAlex record |
| 47 % of the answers were "no" (do not interrupt). Users were more available when entering a room than when leaving; studying, being tired or drying hair made talking hard. | Same study, KAIST press release | [V] press release only (full paper PDF 404) |
| Modified Google Home, 3-week field study, 13 participants; responsiveness predicted with 71.6 % accuracy; boredom and mood correlated with self-reported availability. | Wei, Dingler, Kostakos, IMWUT 5(4) 2021 | [V] Crossref abstract |
| Same deployment: 1,213 logged interactions; interaction errors were frequent even for simple yes/no sampling questions. | Wei et al., CHI 2022 | [V] abstract (search summary of two records); error taxonomy [U] |
| Online survey, N = 47, 8 storyboard scenarios. Usefulness M = 3.73 / 5 but pleasantness 2.94 to 2.95 and appropriateness 2.94. Overall impression tracks appropriateness (r = .925) and pleasantness (r = .817) far more than usefulness (r = .517). Rated better when the user is alone, not in a conversation, and when help is framed as a suggestion, not imposed. Reminders were the most wanted proactive feature (20 people); 15 said timing is crucial. Every scenario got both the best and worst rating from someone (SD > 1.0). | Reicherts et al., CUI 2021 | [V] full text |
| Interviews, N = 15, card sorting of 9 scenarios. Urgency is the main driver of acceptance ("proactivity dilemma": useful but intrusive). People wanted a cue or a permission request before speech, except for urgent or health matters; three levels proposed: non-verbal cue, verbal cue (announce topic, wait), direct intervention. Verbal cues judged most distracting, then audio cues, then visual. After users get used to an intervention, the agent "may get right to the point". | Zargham et al., CUI 2022 | [V] full text |
| Human interrupters (elicitation study) interrupt sooner when urgent, rarely use access rituals ("excuse me"), time interruptions on cues from the other person's task, and change phrasing and delivery to signal urgency. | Edwards, Janssen, Gould, Cowan, CUI 2021 | [V] abstract; N [U] |
| An agent that adapted its interruptions to urgency and task difficulty (modelled on humans) was rated a worse partner and less appropriate than a static agent; all hypotheses rejected. | Edwards, Doyle, Branigan, Cowan, CUI 2024 | [V] abstract; statistics [U] |
| Framework and prototype on when a voice assistant should speak unprompted; risks named: too many interruptions and leaking private information to bystanders. | Miksik et al., arXiv 2020 (tech report) | [V] abstract; no numbers |

Takeaway: there are no published acceptance rates for real proactive hints during a manual task at home. The closest numbers are availability rates for random probes (about half refused) and Likert ratings of imagined scenarios.

### 2. Voice assistants while cooking

| Finding | Source | Mark |
|-|-|-|
| 12 home cooks followed recipes with Alexa reading written instructions aloud. 9 problems: missing the big picture, information overload, fragmentation, time insensitivity, missing details, discarded context, failure to listen, uncommunicated affordances, limits of audio. Spoken steps cannot be skimmed. 8 rewriting strategies proposed (summarize, signpost, split, elaborate, volunteer, reorder, redistribute, visualize). | Hwang, Oza, Callison-Burch, Head, DIS 2023 | [V] arXiv abstract; list of 9 from search summary [U] |
| Conversation analysis of 7 sessions with Google Assistant, then 16 sessions with a wizard-run context-aware agent. The wizard announced proactive suggestions with a sound ("access ritual") and then waited: in the kitchen the sound was **sometimes missed, so the suggestion was never delivered**; when heard, some users answered with an irritated "what is it?". Users mostly ignored suggestions unless critical or very cheap to act on (for example turning down the heat). A suggestion attached as a follow-up question to the current step ("Let simmer for three minutes. Should I start a timer?") got a one-word "Yes." and was received better. Authors: non-verbal cues may not be obvious in noisy, busy settings or during complex tasks. | Jaber et al., "Cooking With Agents", CHI 2024 | [V] full text |
| Wizard-of-Oz cooking, N = 10: 24 % of system turns (46 of 192) were triggered by implicit cues such as "Okay" or "Okie dokie" rather than questions; users acknowledged each instruction with short affirmatives; recipe done in 6.56 min mean, 19 turns. | Vtyurina & Fourney, CHI 2018 | [V] full text |
| 12 people cooking at home with an LLM assistant: wanted context-based instructions, information beyond the recipe, more suggestive responses; some treated it as a partner. | Chan et al., CSCW 2025 ("Mango Mango") | [V] arXiv abstract; method and N [U] |
| Step-aware proactive assistant on AR glasses, 20 users: 90 % found it useful; **60 % preferred text on the display, 30 % audio, 10 % adaptive**; timeliness 40 % excellent, 55 % acceptable; 20 % found guidance too long (mostly experienced users); users valued silence during stable execution and guidance at step transitions; some tolerated false interruptions when they were early reminders. Suppressing repeats cut perceived intrusiveness by over 50 %. | Pro²Assist, Xu et al., IMWUT 2026 (repo T122) | [V] arXiv HTML |

### 3. Auditory display design

| Finding | Source | Mark |
|-|-|-|
| Earcons (abstract musical motives) beat unstructured beeps; musical timbres beat simple tones; rhythm and timbre carry the distinctions; 3 groups of 12 listeners. One redesigned rhythm raised recognition from 49.1 % to 86.6 %. | Brewster, Wright, Edwards, INTERCHI 1993 | [V] full text |
| Auditory icons (caricatures of everyday sounds) proposed as non-arbitrary mappings. | Gaver, Human-Computer Interaction 2(2) 1986 | [V] bibliographic record and summary |
| Mobile notifications: auditory icons beat earcons on intuitiveness, learnability, memorability and preference, over 2 lab studies, a field study and a web study. | Garzonis, Jones, Jay, O'Neill, CHI 2009 | [V] Bristol abstract |
| Earcons must be learned; "if you feel like you have to teach users what an earcon means, don't use an earcon"; keep them few, short and consistent. | Google conversation design guide | [V] (industry guide, not a study) |
| Perceived urgency rises with pulse rate, pitch, repetitions, pitch range, irregular harmonics; urgency order of 13 designed warnings was predicted in advance. | Edworthy, Loxley, Dennis, Human Factors 33(2) 1991 | [V] abstract |
| Urgency coding numbers: more urgent = fast (6 pulses/s), high F0 (800 Hz), 4 units, speeding up, 9-semitone range; less urgent = 1.5 pulses/s, 200 Hz, 1 unit, 3 semitones. Urgency exponents (Hellier et al. 1993): speed 1.35, repetitions 0.5, frequency 0.38. Tones 15 to 25 dB above masked threshold, warnings under 30 dB above it; auditory icons 10 to 20 dB. | FHWA-RD-03-065 (2004) ch. 6, summarizing Edworthy and Hellier | [V] guideline; underlying studies [U] |
| Speech urgency comes from a few acoustic features (synthesizable) and also from word meaning ("Deadly" vs "Note"). | Hellier, Edworthy et al., Human Factors 44(1) 2002 | [V] abstract (search summary); full author list [U] |
| Message length: urgent = one word or a short phrase with fewest syllables; non-urgent = at most 7 information units; navigation 3 to 4. Speech is for detail, flexibility, future events; not for time-critical tasks. | FHWA-RD-03-065 | [V] |
| Long spoken messages disrupted short-term memory; earcons, auditory icons and **single keywords did not**; earcons gave slow responses. | Vilimek & Hempel, ICAD 2005 | [V] abstract (search snippet); numbers [U] |
| **Tone before speech**: in a cockpit simulator, an alerting tone before a synthesized voice warning lengthened total response time; one extra word did not. FHWA: a preceding tone "did not produce faster response times". A later paper reports an informative priority tone was faster than a non-specific tone. | Simpson & Williams, Human Factors 22(3) 1980; FHWA; James (IOA, year [U]) | Simpson [U] (abstract via search only); FHWA statement [V]; James [U] |
| Speech rate: listeners young and older comfortable at about 150 to 200 words per minute; faster TTS lowers comprehension. | Sutton et al. (cited in search summary); TTS persuasion study | [U] |
| Medical alarm standard IEC 60601-1-8: three priorities; high = fast bursts of about 10 pulses, medium = 3 slower pulses, low = 1 or 2 slow pulses; higher priority louder. Alternative alarm sets (auditory icons) were recognised and remembered better than the standard's melodies. | IEC 60601-1-8 (secondary summaries); Edworthy et al., Human Factors 59(7) 2017 | [U] both (paywalled standard; repository blocked) |
| Kitchen noise: with the range hood at its highest setting, A-weighted kitchen levels exceeded 57 dB in all 14 homes measured. | Singer, Delp, Apte, Price, Indoor Air (2011/2012) | [V] OSTI abstract (a secondary summary said 56 dB; OSTI says 57) |
| Bone-conducted distractor sounds pulled localization of environmental sounds toward them and raised localization error (masking), whether or not attended. | Applied Ergonomics 61:144-158, 2017 (authors not checked) | [U] |
| Ray-Ban Meta open-ear speakers are "directional", built to limit leakage. No academic study of open-ear glasses audio for notifications was found. | Meta product pages | [U] vendor claim; absence of studies is a search result, not proof |

### 4. Audio interruption during a manual task

| Finding | Source | Mark |
|-|-|-|
| Multiple resource theory: interference is larger when tasks share stage, modality (auditory vs visual), code (verbal vs spatial) and response (manual vs vocal). Model predictions correlate highly with multitask driving data. | Wickens, TIES 3(2) 2002; Human Factors 50(3) 2008 | [V] abstracts |
| Implication (inference, not measured in cooking): an auditory-verbal hint competes little with visual-spatial manual work (whisking, stirring) but competes with verbal work (reading the recipe, talking). A vocal reply competes less with hands than a gesture. | Derived from Wickens | inference |
| Visual vs aural instructions: one Wizard-of-Oz espresso study found visual better for operation details and audio for intent. | Found in search only; title and authors not confirmed | [U] |
| No controlled study was found comparing speech vs tone interruptions on manual cooking performance. | Search result | gap |

### 5. Smart glasses audio assistants

| Finding | Source | Mark |
|-|-|-|
| Meta "Live AI": continuous camera and mic session, no wake word for follow-ups; Meta said that "eventually" it will give suggestions "before you ask" at the right moment: not shipped as of the cited coverage. | Press (9to5Google, Engadget, MacRumors, Dec 2024) | [U] press, not checked for current status |
| ProMemAssist: working-memory model times help on glasses; 12-user study, more selective help, more engagement, fewer perceived interruptions than an LLM baseline. | Pu et al., UIST 2025 (repo T134) | [V] search summary of arXiv abstract; modality of delivery [U] |
| Sensible Agent: what and how to deliver depends on urgency, sensory load, social context (40 participants, 960 scenarios). | Lee et al., UIST 2025 (repo T9) | covered in first review |
| ProAgent: proactive agent on AR glasses, 20 users, 85 % willing to use daily; delivery modality not stated. | Yang et al., arXiv 2512.06721 | [V] abstract |
| No peer-reviewed study of **audio-only** proactive prompts on camera glasses was found. | Search result | gap |

### 6. One-word replies, acknowledgement, escalation

| Finding | Source | Mark |
|-|-|-|
| Cooks spontaneously acknowledge spoken steps with "okay" (24 % of system turns triggered this way). | Vtyurina & Fourney 2018 | [V] |
| A proactive offer phrased as a yes/no question got one-word acceptance and better engagement than an announced suggestion. | Jaber et al. 2024 | [V] (qualitative fragments) |
| Users asked for permission requests ("I noticed something, shall I tell you?") for non-urgent topics. | Zargham et al. 2022 | [V] |
| Even simple spoken yes/no answers produced frequent recognition and interaction errors in homes. | Wei et al. CHI 2022 | [V] abstract |
| Voice medication reminders: only about 15 % of doses within 5 min of the reminder, about 64 % within 30 min (5 monitored people); self-report overestimates adherence. | Shade, Rector, Kupzyk, JMIR Formative Research 2021 | [U] search summary |
| Escalation in alarm design: priority levels with distinct sounds; acknowledgement and pause rules exist in IEC 60601-1-8 but were not readable (paywalled). No study found on spoken-hint escalation. | IEC 60601-1-8 | [U] / gap |

## (b) Design implications for our audio agent

Strength scale: **Strong** = replicated lab or field evidence close to our case; **Moderate** = one good study or a guideline built on several; **Weak** = analogy from another domain or a single qualitative observation; **None** = our own reasoning.

| Decision | Recommendation | Evidence | Strength |
|-|-|-|-|
| Earcon for severity 2 (safety) | One informative, urgency-coded earcon that is itself the alarm: 3 to 4 fast pulses (about 6 per s), high fundamental (about 800 Hz) with harmonics, wide pitch range, then the spoken phrase at once with no gap or wait for permission. Do not add a separate generic "attention" tone on top. Must not resemble the severity 1 cue. | Edworthy 1991; FHWA urgency table; Simpson & Williams (generic tone slows response); Zargham (direct intervention accepted for urgent); IEC priority scheme | Moderate (urgency mapping strong; transfer to open-ear glasses untested) |
| Cue for severity 1 (hint) | Default: no separate earcon; start speech directly with a one-word topic ("Eggs:" or "Whisk:") so the first word works as the cue. Alternative to test: a soft, short (well under 0.5 s), low-urgency single chime (slow, low pitch, 1 unit) followed by speech without waiting for a reply. Never a "sound, then wait for 'yes?'" ritual. | Jaber 2024 (sound-then-wait was missed in the kitchen and irritated users); Vilimek (single keywords cheap); Google guide (do not use an earcon that needs teaching); Zargham (users want a cue, but verbal cue most distracting) | Weak to moderate (conflicting preferences; pilot A/B needed) |
| Earcon style | If earcons are used, keep exactly two, very different, consistent every time; prefer an everyday-sound flavour (auditory icon style) or musical timbre over pure beeps. | Garzonis 2009; Brewster 1993; Edworthy 2017 [U] | Moderate |
| Message length | Hint: one information unit (topic + question), about 5 to 9 words, 2 to 3.5 s. Alert: 1 to 4 words after the earcon ("Pan is smoking. Heat off."). Keep the 2 to 4 s budget; drop explanations. | FHWA (urgent: one word or short phrase; non-urgent at most 7 units); Vilimek (long speech hurts memory); Hwang (information overload); Pro²Assist (20 % found guidance too long) | Moderate |
| Speech rate | About 150 to 170 words per minute (lower end of the 150 to 200 comfort range) because of divided attention and kitchen noise; do not speed up to fit long text, shorten the text instead. | Sutton et al. [U]; TTS comprehension falls with rate [U] | Weak |
| Loudness | Measure the masked threshold at the ear with hood on and off; set cues about 15 to 25 dB above it and keep warnings under 30 dB above. With a hood above 57 dB(A), assume speech must be in the high 60s to 70s dB at the ear; check the glasses can reach it. | FHWA; Singer (hood > 57 dB(A)) | Moderate for the rule; unknown for Ray-Ban output |
| Wording | Phrase hints as a question or suggestion ("Did you whisk the eggs?"), not an order; keep alerts imperative. | Reicherts (suggestive framing rated better); Zargham (polite but concise); Jaber (question offers accepted) | Moderate |
| Repeat and escalation | Severity 1: say once; never repeat the same topic (keeps the 1 false per hour budget honest); escalate only if the vision state turns into a safety condition, which is then a new severity 2 event. Severity 2: repeat the earcon plus phrase at a fixed interval (for example every 10 to 15 s) until the condition clears in vision or the user says "OK", with a cap. | Pro²Assist (repeat suppression halves intrusiveness); alarm fatigue (first review); IEC priority logic [U] | Weak (no study of spoken-hint escalation) |
| One-word reply | Allow but never require it: small fixed vocabulary ("yes", "done", "no", "later", "repeat", "OK"); no reply means no penalty and no re-prompt for severity 1. "Repeat" is useful because spoken hints cannot be re-read. Use replies as a label for the pilot (heard and understood). Note: this needs local speech recognition, which is outside the current K2 scope (audio out); treat as a deployment option to confirm with the author. | Vtyurina (users say "okay" anyway); Jaber (one-word "Yes" to offers); Wei 2022 (spoken answers error-prone, so do not depend on them); Hwang (cannot skim audio) | Moderate for "allow", weak for "prefer over one-way" (no direct comparison found) |
| Timing at home | Speak at step transitions from the step log (the nearest proxy for a breakpoint we have) rather than mid-action; for omissions, wait until the step after the skipped one has started (that is when the omission is real). Severity 2 is never delayed. Test alone first: acceptance drops with other people present. | Cha (busyness, dual-task conflict; 47 % refusals at random times); Pro²Assist (guidance valued at transitions); Iqbal & Bailey (first review); Reicherts (alone rated better) | Moderate for "avoid mid-action", weak for step boundaries as the proxy |
| Rate per hour | 1 to 6 hints per hour is consistent with the evidence that usefulness does not offset low appropriateness; no study gives a tolerable spoken-hint rate. | Reicherts; alarm fatigue (first review) | Weak |

## (c) What a small home pilot (N = 1 to 3) could measure

Design notes:
- An egg session lasts about 5 to 10 min, so at 1 to 6 hints per hour most real sessions get zero hints. Plan **scripted sessions**: the cook is asked in advance to skip or delay one step in some sessions (like CaptainCook4D-style planned mistakes), plus normal sessions to count false hints. Pre-register which sessions have which script.
- Within-person A/B across sessions, counterbalanced: hint cue (no chime vs soft chime); optionally speech rate (150 vs 180 wpm). With N = 1 to 3, report per-person counts and per-hint tables, no significance tests.
- Record everything on the laptop only; Ray-Ban recordings never leave it.

| Measure | How | Checks |
|-|-|-|
| Detection | Did the cook react (speech, head turn, pause of hands) within 5 s of the hint? Code from the video; plus "Did you hear a hint?" at the end | Masking, chime vs no chime, loudness |
| Understanding | Post-session: cook repeats each hint from memory; correct action taken? | Message length, speech rate |
| Compliance and latency | Time from hint end to the corrective action (from video); share acted on within 30 s and within the step | Usefulness, timing |
| Manual disruption | Did the hands stop, and for how long (video)? Any spill or dropped tool near a hint? | Dual-task cost of speech |
| Moment quality | Video-cued recall after the session: for each hint, "good moment?" (yes / no) and annoyance 1 to 5 | Timing at step boundaries |
| False hints per hour | Hints on normal sessions that did not match a real error, reviewed by the author | 1 false per hour target |
| Missed errors | Scripted errors with no hint | Recall of the vision side |
| Reply use | If allowed: share of hints answered, words used, recognition errors | One-word reply value |
| Noise | Sound level meter (or calibrated phone app, disclosed) at the ear: hood off, hood on, frying | Loudness rule |
| Overall | Raw NASA-TLX and a short interview: chime or no chime, too often, too long, would keep it on | Preferences |

Decision rules to state before running (examples): keep the soft chime only if detection improves by at least one hint per person and annoyance does not rise by more than 1 point; treat the length rule as met if every hint is recalled correctly at least 80 % of the time.

## (d) References

Zotero: checked against a copy of zotero.sqlite (live file untouched). "No" means not in the library.

| # | Title | Authors | Year | Venue | URL | Mark | Repo T | Zotero |
|-|-|-|-|-|-|-|-|-|
| R1 | "Hello There! Is Now a Good Time to Talk?": Opportune Moments for Proactive Interactions with Smart Speakers | N. Cha, A. Kim, C. Y. Park, S. Kang, M. Park, J.-G. Lee, S. Lee, U. Lee | 2020 | IMWUT 4(3) | https://doi.org/10.1145/3411810 | [V] abstract | none | No |
| R2 | Understanding User Perceptions of Proactive Smart Speakers | J. Wei, T. Dingler, V. Kostakos | 2021 | IMWUT 5(4) | https://doi.org/10.1145/3494965 | [V] abstract | none | No |
| R3 | What Could Possibly Go Wrong When Interacting with Proactive Smart Speakers? A Case Study Using an ESM Application | J. Wei, B. Tag, J. R. Trippas, T. Dingler, V. Kostakos | 2022 | CHI | https://doi.org/10.1145/3491102.3517432 | [V] abstract; subtitle [U] | none | No |
| R4 | May I Interrupt? Diverging Opinions on Proactive Smart Speakers | L. Reicherts, N. Zargham, M. Bonfert, Y. Rogers, R. Malaka | 2021 | CUI | https://doi.org/10.1145/3469595.3469629 | [V] full text | none | No |
| R5 | Understanding Circumstances for Desirable Proactive Behaviour of Voice Assistants: The Proactivity Dilemma | N. Zargham, L. Reicherts, M. Bonfert, S. T. Völkel, J. Schöning, R. Malaka, Y. Rogers | 2022 | CUI | https://doi.org/10.1145/3543829.3543834 | [V] full text | none | No |
| R6 | Eliciting Spoken Interruptions to Inform Proactive Speech Agent Design | J. Edwards, C. Janssen, S. Gould, B. R. Cowan | 2021 | CUI | https://arxiv.org/abs/2106.02077 | [V] abstract | none | No |
| R7 | Comparing Perceptions of Static and Adaptive Proactive Speech Agents | J. Edwards, P. R. Doyle, H. P. Branigan, B. R. Cowan | 2024 | CUI | https://arxiv.org/abs/2405.07528 | [V] abstract | none | No |
| R8 | Building Proactive Voice Assistants: When and How (not) to Interact | O. Miksik et al. (20 authors) | 2020 | arXiv tech report | https://arxiv.org/abs/2005.01322 | [V] abstract | none | No |
| R9 | Cooking With Agents: Designing Context-aware Voice Interaction for Complex Tasks | R. Jaber, S. Zhong, S. Kuoppamäki, A. Hosseini, I. Gessinger, D. P. Brumby, B. R. Cowan, D. McMillan | 2024 | CHI | https://doi.org/10.1145/3613904.3642183 | [V] full text | none | No |
| R10 | Rewriting the Script: Adapting Text Instructions for Voice Interaction | A. Hwang, N. Oza, C. Callison-Burch, A. Head | 2023 | DIS | https://doi.org/10.1145/3563657.3596059 (arXiv 2306.09992) | [V] abstract; DOI via researchr [U] | none | No |
| R11 | Exploring the Role of Conversational Cues in Guided Task Support with Virtual Assistants | A. Vtyurina, A. Fourney | 2018 | CHI | https://doi.org/10.1145/3173574.3173782 | [V] full text | none | No |
| R12 | "Mango Mango, How to Let The Lettuce Dry Without A Spinner?": Exploring User Perceptions of Using An LLM-Based Conversational Assistant Toward Cooking Partner | S. Chan, J. Li, B. Yao, A. Mahmood, C.-M. Huang, H. Jimison, E. D. Mynatt, D. Wang | 2025 | CSCW | https://arxiv.org/abs/2310.05853 | [V] abstract | none | No |
| R13 | Pro²Assist: Continuous Step-aware Proactive Assistance with Multi-modal Egocentric Perception for Long-horizon Procedural Tasks | Xu et al. | 2026 | IMWUT | https://arxiv.org/abs/2605.04227 | [V] HTML | T122 | Yes |
| R14 | An Evaluation of Earcons for Use in Auditory Human-Computer Interfaces | S. A. Brewster, P. C. Wright, A. D. N. Edwards | 1993 | INTERCHI | https://doi.org/10.1145/169059.169179 | [V] full text | none | No |
| R15 | Auditory Icons: Using Sound in Computer Interfaces | W. W. Gaver | 1986 | Human-Computer Interaction 2(2) | https://doi.org/10.1207/s15327051hci0202_3 | [V] record | none | No |
| R16 | Auditory Icon and Earcon Mobile Service Notifications: Intuitiveness, Learnability, Memorability and Preference | S. Garzonis, S. Jones, T. Jay, E. O'Neill | 2009 | CHI | http://dl.acm.org/citation.cfm?id=1518932 | [V] abstract | none | No |
| R17 | Improving Auditory Warning Design: Relationship between Warning Sound Parameters and Perceived Urgency | J. Edworthy, S. Loxley, I. Dennis | 1991 | Human Factors 33(2) | https://doi.org/10.1177/001872089103300206 | [V] abstract | none | No |
| R18 | The Perceived Urgency of Speech Warnings: Semantics versus Acoustics | E. Hellier, J. Edworthy, et al. (full list not checked) | 2002 | Human Factors 44(1) | https://doi.org/10.1518/0018720024494810 | [U] | none | No |
| R19 | In-Vehicle Display Icons and Other Information Elements, Vol. I, ch. 6 (FHWA-RD-03-065) | Federal Highway Administration (authors not listed on page) | 2004 | US DOT report | https://www.fhwa.dot.gov/publications/research/safety/03065/06.cfm | [V] | none | No |
| R20 | Effects of Speech and Non-Speech Sounds on Short-Term Memory and Possible Implications for In-Vehicle Use | R. Vilimek, T. Hempel | 2005 | ICAD | https://repository.gatech.edu/entities/publication/a8db2f1a-2921-4b53-aeb1-b030381c3707 | [V] abstract snippet | none | No |
| R21 | Response Time Effects of Alerting Tone and Semantic Context for Synthesized Voice Cockpit Warnings | C. A. Simpson, D. H. Williams | 1980 | Human Factors 22(3) | https://doi.org/10.1177/001872088002200306 | [U] | none | No |
| R22 | Multiple Resources and Performance Prediction | C. D. Wickens | 2002 | Theoretical Issues in Ergonomics Science 3(2) | https://doi.org/10.1080/14639220210123806 | [V] record; volume [U] | none | No |
| R23 | Multiple Resources and Mental Workload | C. D. Wickens | 2008 | Human Factors 50(3) 449-455 | https://doi.org/10.1518/001872008X288394 | [V] Crossref | none | No |
| R24 | Performance of Installed Cooking Exhaust Devices | B. C. Singer, W. W. Delp, M. G. Apte, P. N. Price | 2011 (online) / 2012 | Indoor Air | https://www.osti.gov/biblio/1055699 | [V] abstract | none | No |
| R25 | The effects of distractor sounds presented through bone conduction headphones on the localization of critical environmental sounds | authors not checked | 2017 | Applied Ergonomics 61 | https://pubmed.ncbi.nlm.nih.gov/28237013/ | [U] | none | No |
| R26 | The Recognizability and Localizability of Auditory Alarms | J. Edworthy et al. | 2017 | Human Factors 59(7) | not fetched | [U] | none | No |
| R27 | IEC 60601-1-8: alarm systems for medical electrical equipment | IEC | 2006, amended 2012 and 2020 | standard | https://webstore.iec.ch | [U] | none | No |
| R28 | ProMemAssist: Exploring Timely Proactive Assistance Through Working Memory Modeling in Multi-Modal Wearable Devices | Pu et al. | 2025 | UIST | https://arxiv.org/abs/2507.21378 | [V] abstract summary | T134 | Yes |
| R29 | ProAgent: Harnessing On-Demand Sensory Contexts for Proactive LLM Agent Systems in the Wild | B. Yang et al. | 2025 | arXiv | https://arxiv.org/abs/2512.06721 | [V] abstract | none | No |
| R30 | Sensible Agent: A framework for unobtrusive interaction with proactive AR agents | G. Lee et al. | 2025 | UIST | https://dl.acm.org/doi/pdf/10.1145/3746059.3747748 | first review | [9] / T9 list | Yes |
| R31 | Voice Assistant Reminders and the Latency of Scheduled Medication Use in Older Adults With Pain | M. Shade, K. Rector, K. Kupzyk | 2021 | JMIR Formative Research | https://formative.jmir.org/2021/9/e26361 | [U] | none | No |
| R32 | Google Assistant conversation design: Earcons | Google | n.d. | design guide | https://developers.google.com/assistant/conversation-design/earcons | [V] | none | No |
| R33 | Meta Live AI coverage (firmware v11) | 9to5Google, Engadget, MacRumors | 2024 | press | https://9to5google.com/2024/12/17/metas-ray-ban-smart-glasses-adding-live-ai-that-works-like-googles-project-astra/ | [U] | none | No |

Not found despite searching: an acceptance rate for real proactive spoken hints during cooking; a study of tone-before-hint preference for voice agents; any peer-reviewed user study of proactive audio on Ray-Ban Meta or other camera glasses without a display; a study of escalation for non-safety spoken hints. These gaps are themselves the case for the pilot.
