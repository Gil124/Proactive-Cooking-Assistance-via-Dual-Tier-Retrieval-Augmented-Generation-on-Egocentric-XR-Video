"""The agent's intervention policy for the audio-only prototype (Notes/26 §1, AG04). No model calls; pure logic.

Inputs, pushed as they arrive: Fusion's omission alerts (`omission(t, step, missing, keep)`; keep = 1 − the largest
P(yes) that a named parent was done, FU16), K2 sightings of steps (`seen(t, step)`), and K1 timers (`start_timer(t,
step, seconds)` when a K1 step with a duration starts, `stop_timer(t, step)` when K2 sees it end). `tick(t)` returns
the utterances to play now, each {t, severity, earcon, text}.

Decisions (adopted or design values, each named):
- D_t = 1 hint: spoken iff calibrated P(true) ≥ p* = C_FA / (C_FA + C_miss) (AG04: 2 : 1 → 2/3); calibration =
  logistic on logit(keep), coefficients in `CAL` (fitted on all 14 CaptainCook4D dev videos, wording 1).
- Say once: a step named in a spoken hint is never named again (AG01, exploratory; literature: repeats).
- One channel: nothing overlaps; an alert (D_t = 2) pre-empts queued hints and is never deferred (design).
- No waiting for a pause (AG02: no K2 signal marks one; AG03 pending).
- D_t = 2 from K1 timers only (no vision sensor for doneness, E40 / E48): spoken when a timed step runs past its
  duration by `MARGIN` s; repeated once after `REPEAT` s if still running (design values, not validated). The step
  log cannot start or stop such timers (AG06, AG07), so `start_timer` / `stop_timer` are for a future reliable signal.
- Pan check (D_t = 1): `food(t, text)` with each K2 FOOD line. Food named in a pan / pot in 2 of 3 looks starts the
  state (AG09: catches 73 to 77 % of cooking steps at their start); a 60 s gap ends it. Past `CHECK_AFTER` s one
  spoken check, worded as a check because the state outlives cooking a third of the time (AG10).
- A valid alternative is not an error (author, 2026-12-05: proactive, not a "meat robot"): steps in `hold` (K1
  preference-point steps, until Fusion's tracking is branch-aware) are never named in a hint.
- Answered by doing (author's notes: questions the cook "can answer visually"): a step named in a hint and seen
  within `REPLY_S` s counts as acted on; this is the reaction signal, no voice needed.
- Fading by competence (author's notes: zone of proximal development; "fading"): `learner` holds, per step, the
  sessions in which this cook did it with no hint; each one halves the gap to 1 of that step's bar,
  p*_step = 1 − (1 − p*) · 0.5^k (k capped at 3). A hint that was needed (acted on) does not fade. Safety (D_t = 2)
  never fades. Design values, not validated (no multi-session data with hints).
`--check`: replays AG04's wording-1 alerts and asserts the same hints as AG04's H1 arm.
"""
import math
import sys

COSTS = (2.0, 1.0)  # C_FA : C_miss for a spoken hint (AG04; author decision pending)
CAL = (1.291, 0.982)  # (intercept, slope) on logit(keep): `--check` refits it on all 14 dev videos (FU16 wording 1)
WORDS_PER_S = 2.5
MARGIN, REPEAT = 15.0, 30.0
REPLY_S, FADE_CAP = 60.0, 3
CHECK_AFTER, STATE_GAP = 180.0, 60.0  # design values: the author sets CHECK_AFTER for the egg test (K1 "Cook eggs": 60 s)
VESSEL = ("pan", "pot", "wok", "saucepan")
# K1 steps not speakable in the egg test until K1 is atomic (Fusion FU28: compound recipe steps hide these roles)
HOLD_K1 = ("crack_the_eggs_into_a_bowl", "melt_butter", "spread_butter_in_pan", "heat_pan_with_oil_or_butter",
           "move_pan_to_heat_source", "pour_oil_into_pan")
MAX_WORDS = 5  # words of a step's name: a hint ≤ 9 words (Notes/26b: one unit, 5 to 9 words; up to 34 words took 12 s)
HINT_EARCON = None  # Notes/26b: no earcon before a hint by default; "chime" is the pilot's A/B arm


def hint_text(names):
    """One step, at most MAX_WORDS of its name, then a count of the others: every named step counts as said."""
    first = " ".join(names[0].split()[:MAX_WORDS])
    more = len(names) - 1
    return f"Did you skip {first}" + (f", and {more} more?" if more else "?")


def logit(x):
    x = min(max(x, 1e-4), 1 - 1e-4)
    return math.log(x / (1 - x))


class Policy:
    def __init__(self, costs=COSTS, cal=CAL, hold=(), learner=None):
        self.pstar = costs[0] / (costs[0] + costs[1])
        self.cal = cal
        self.said, self.done = set(), set(hold)
        self.learner = learner if learner is not None else {}  # step -> {"unprompted": k, "hinted": n, "acted": m}
        self.pending, self.seen_steps = {}, set()
        self.hints, self.timers, self.out = [], {}, []
        self.busy_until = -1e9
        self.recent, self.pan = [], None  # last 3 FOOD looks; {"start", "last", "said"} while the state is on

    def p_true(self, keep):
        a, b = self.cal
        return 1 / (1 + math.exp(-(a + b * logit(keep))))

    def bar(self, step):
        k = min(self.learner.get(step, {}).get("unprompted", 0), FADE_CAP)
        return 1 - (1 - self.pstar) * 0.5 ** k

    def omission(self, t, step, missing, keep):
        missing = [p for p in missing if self.p_true(keep) >= self.bar(p)]
        if missing:
            self.hints.append({"t": t, "step": step, "missing": list(missing)})

    def seen(self, t, step):
        self.done.add(step)
        self.seen_steps.add(step)
        if step in self.pending and t - self.pending.pop(step) <= REPLY_S:
            self.learner.setdefault(step, {}).setdefault("acted", 0)
            self.learner[step]["acted"] += 1

    def end_session(self):
        """Update the learner model: steps done with no hint this session count towards fading. Returns it (to save)."""
        for step in self.seen_steps - self.said:
            e = self.learner.setdefault(step, {})
            e["unprompted"] = e.get("unprompted", 0) + 1
        for step in self.said:
            e = self.learner.setdefault(step, {})
            e["hinted"] = e.get("hinted", 0) + 1
        return self.learner

    def food(self, t, text):
        words = (text or "").lower().replace(",", " ").split()
        on = any(w in VESSEL for w in words)
        self.recent = (self.recent + [on])[-3:]
        if self.pan and t - self.pan["last"] >= STATE_GAP:
            self.pan = None
        if on and self.pan:
            self.pan["last"] = t
        elif on and sum(self.recent) >= 2:
            self.pan = {"start": t, "last": t, "said": False}

    def start_timer(self, t, step, seconds):
        self.timers[step] = {"due": t + seconds + MARGIN, "n": 0}

    def stop_timer(self, t, step):
        self.timers.pop(step, None)

    def _say(self, t, sev, text):
        u = {"t": t, "severity": sev, "earcon": "alarm" if sev == 2 else HINT_EARCON, "text": text}
        self.out.append(u)
        self.busy_until = t + len(text.split()) / WORDS_PER_S + 0.5
        return u

    def tick(self, t):
        now = []
        for step, tm in list(self.timers.items()):
            if t >= tm["due"] and t >= self.busy_until:
                now.append(self._say(t, 2, f"Check the pan: {step} is running long."))
                tm["n"] += 1
                if tm["n"] >= 2:
                    del self.timers[step]
                else:
                    tm["due"] = t + REPEAT
        p = self.pan
        if p and not p["said"] and t - p["start"] >= CHECK_AFTER and t >= self.busy_until:
            p["said"] = True
            now.append(self._say(t, 1, f"The pan has been cooking for {int(CHECK_AFTER // 60)} minutes: check it."))
        while self.hints and t >= self.busy_until:
            h = self.hints.pop(0)
            names = [p for p in h["missing"] if p not in self.said and p not in self.done]
            if names:
                self.said.update(names)
                self.pending.update({p: t for p in names})
                now.append(self._say(t, 1, hint_text(names)))
        return now


def fit_calibration(alerts, ks):
    """(intercept, slope) of P(true | logit keep) on labelled alerts."""
    from sklearn.linear_model import LogisticRegression
    m = LogisticRegression(C=1e6).fit([[logit(ks[a["qid"]])] for a in alerts], [a["true"] for a in alerts])
    return float(m.intercept_[0]), float(m.coef_[0, 0])


def check():
    """Replay AG04 wording 1 per video with that video's held-out calibration; same hints as H1's say_once."""
    import json
    sys.path[:0] = ["src", "scripts", "scripts/fusion", "scripts/agent"]
    from ag01_replay import DEV, RUNS, fine_logs, gold_starts, is_true, named_alerts, parents
    from ag04_cost_threshold import PSTAR, say_once
    P = parents()
    logs, _ = fine_logs()
    got = json.loads((RUNS / "fu16_alert_pyes.json").read_text())
    A = {}
    for v in DEV:
        st = [(s["t_start"], s["text"]) for s in sorted(logs[v], key=lambda s: s["t_start"])]
        A[v] = named_alerts(st, P[v.split("_")[0]])
        for a in A[v]:
            a["qid"], a["true"] = f"{v}@{a['t']}", is_true(a["missing"], a["t"], gold_starts(v))
    al = [a for v in DEV for a in A[v]]
    ks = {a["qid"]: 1 - min(max(got[a["qid"]][p] or [0.0]) for p in a["missing"]) for a in al}
    n = 0
    for v in DEV:
        cal = fit_calibration([a for a in al if not a["qid"].startswith(v + "@")], ks)
        pol = Policy(cal=cal)
        mine = []
        for a in sorted(A[v], key=lambda a: a["t"]):
            pol.omission(a["t"], a["step"], a["missing"], ks[a["qid"]])
            mine += [(a["t"], u["text"]) for u in pol.tick(a["t"])]
        ref = [(m["t"], hint_text(m["names"]))
               for m in say_once(A[v], lambda a, c=cal: 1 / (1 + math.exp(-(c[0] + c[1] * logit(ks[a["qid"]])))) >= PSTAR)]
        assert mine == ref, (v, mine, ref)
        n += len(mine)
    print(f"check passed: {n} hints, identical to AG04 H1 (wording 1) on {len(DEV)} videos")
    print("deployment calibration (all dev videos):", fit_calibration(al, ks))


if __name__ == "__main__":
    if "--check" in sys.argv:
        check()
