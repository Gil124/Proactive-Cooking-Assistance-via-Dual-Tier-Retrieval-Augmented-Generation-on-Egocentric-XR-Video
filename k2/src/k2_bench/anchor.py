"""
K2 anchored memory (E21, Notes/17 D12): a bounded registry of the things in use, so the memory
can say that the bowl at 12:00 is the eggs whisked at 04:00.

The VLM never owns identity. Each call it sees a numbered menu of known things and answers one
line, `Thing: <n> <state>` (one from the menu), `Thing: new <noun>: <state>` or `Thing: none`.
This code creates, merges and updates entries (ReflectWorld-MM [T45], FOLIO [T46]):
- score ×0.75 per call, +1 when referenced; menu = top 4 in full + up to 8 by name;
- an entry unseen for `retire_s` leaves the menu (it stays in the log);
- before trusting NEW, a deterministic matcher: same head noun (after an alias table) and no
  colour or material conflict → the existing entry (FOLIO's matcher), else a new id.
K2 does not know K1: nouns and states are the model's own words.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

ALIASES = {"skillet": "pan", "frying pan": "pan", "frypan": "pan", "saucepan": "pot",
           "chopping board": "cutting board", "board": "cutting board", "dish": "plate",
           "mixing bowl": "bowl", "spatula": "spatula", "turner": "spatula",
           "eggs": "egg", "tomatoes": "tomato", "onions": "onion", "knives": "knife",
           "bowls": "bowl", "plates": "plate", "pans": "pan", "spoons": "spoon",
           "cup": "cup", "mug": "cup", "jar": "jar", "container": "container"}
COLOURS = {"red", "green", "blue", "white", "black", "yellow", "orange", "brown", "grey",
           "gray", "pink", "purple", "silver", "clear", "glass", "metal", "steel", "wooden",
           "plastic", "ceramic", "small", "large", "big"}
STOP = {"a", "an", "the", "of", "with", "some", "and", "in", "on"}
TEMPLATE = re.compile(r"(?i)what it is|how it looks|at most 6 words|its number|"
                      r"glass jar: half full of oil|blue bowl: plastic, on the counter")
GENERIC = {"object", "item", "thing", "something", "stuff", "food", "ingredient", "ingredients",
           "item", "items", "hand", "hands"}


HANDS = {"hand", "hands", "finger", "fingers", "arm"}
SIZES = {"small", "large", "big"}
STORAGE = {"drawer", "container", "bottle", "bag", "box", "plate", "jar", "lid", "cabinet",
           "cupboard", "shelf"}


MATERIALS = {"glass", "metal", "steel", "wooden", "plastic", "ceramic", "clear"}


def _conflict(a: set[str], b: set[str]) -> bool:
    """Both name a colour (or both a material) and share none: white vs blue plastic container."""
    for kind in (COLOURS - SIZES - MATERIALS, MATERIALS):
        x, y = a & kind, b & kind
        if x and y and x.isdisjoint(y):
            return True
    return False


def attrs_of(text: str) -> set[str]:
    """Colour, material and size words anywhere in a state ('small and blue, in hand')."""
    return set(re.findall(r"[a-z]+", (text or "").lower())) & COLOURS


def head_noun(noun: str) -> tuple[str, set[str]]:
    """'small white ceramic bowl' → ('bowl', {'small', 'white', 'ceramic'})."""
    words = [w for w in re.findall(r"[a-z]+", noun.lower()) if w not in STOP]
    if not words:
        return "", set()
    for n in (2, 1):  # two-word aliases first ("frying pan", "cutting board")
        tail = " ".join(words[-n:])
        if len(words) >= n and tail in ALIASES:
            return ALIASES[tail], set(words[:-n]) & COLOURS
    w = words[-1]
    w = ALIASES.get(w, w[:-1] if w.endswith("s") and len(w) > 3 and not w.endswith("ss") else w)
    return w, set(words[:-1]) & COLOURS


@dataclass
class Entry:
    id: str
    noun: str
    head: str
    attrs: set[str]
    state: str
    first_t: float
    last_t: float
    score: float = 1.0
    refs: int = 0
    history: list = field(default_factory=list)  # (t, state)


def parse_thing(line: str) -> tuple[str, str | int | None, str, str]:
    """Current format, name first: 'whisked eggs: in white bowl = 2' → ('ref', 2, 'in white
    bowl', 'whisked eggs'); 'frying pan: on the stove = new' → ('new', 'frying pan', 'on the
    stove', 'frying pan'). Older format: '2 now in the pan', 'new bowl: whisked eggs'.
    'none' → ('none', None, '', '')."""
    s = " ".join((line or "").replace("**", "").split()).strip(" .")
    s = re.sub(r"(?i)^thing\s*:\s*", "", s)
    if not s or re.match(r"(?i)^none\b", s):
        return "none", None, "", ""
    if TEMPLATE.search(s):  # copied the instruction or the prompt's example: not an answer
        return "unparsed", None, s, ""
    s = s.replace("<", "").replace(">", "")
    m = re.match(r"(?i)^(.*?)\s*=\s*\[?(new|\d+)\]?\s*\.?$", s)
    if m:
        name, _, state = m[1].partition(":")
        name, state = name.strip(" .-"), state.strip(" .-")
        if m[2].lower() == "new":
            return "new", name, state, name
        return "ref", int(m[2]), state, name
    k, key, state = _parse_old(s)
    if k == "unparsed" and ":" in s:  # '<name>: <state>' without '= …': treat as a proposal
        name, _, state = s.partition(":")
        return "new", name.strip(), state.strip(), name.strip()
    return k, key, state, key if k == "new" else ""


def _parse_old(s: str):
    m = re.match(r"^\[?(\d+)\]?\s*[:\-–,]?\s*(.*)$", s)
    if m:
        return "ref", int(m[1]), m[2].strip()
    m = re.match(r"(?i)^new\s*[:\-–]?\s*([^:;,\-–]+?)\s*[:\-–;,]\s*(.*)$", s)
    if m:
        return "new", m[1].strip(), m[2].strip()
    m = re.match(r"(?i)^new\s*[:\-–]?\s*(.+)$", s)
    if m:
        return "new", m[1].strip(), ""
    return "unparsed", None, s


class Registry:
    def __init__(self, decay: float = 0.75, full: int = 4, names: int = 8,
                 retire_s: float = 180.0, menu_state: bool = True, revive: bool = False,
                 storage_strict: bool = False):
        self.decay, self.full, self.names, self.retire_s = decay, full, names, retire_s
        # E21c (author audit of dev21n): retired pans / laptops came back as duplicates (gaps of
        # 6–17 min), and every wrong link was a look-alike drawer, container, bottle, bag or plate
        self.revive, self.storage_strict = revive, storage_strict
        self.menu_state = menu_state  # False: names only, so the model cannot echo a stale state
        self.entries: list[Entry] = []
        self.counts: dict[str, int] = {}
        self.menu_ids: list[str] = []
        self.stats = {"ref": 0, "ref_vetoed": 0, "new": 0, "merged_new": 0, "none": 0,
                      "unparsed": 0, "bad_ref": 0}

    def active(self, t: float) -> list[Entry]:
        return [e for e in self.entries if t - e.last_t <= self.retire_s]

    def menu(self, t: float) -> str:
        """Numbered menu shown to the VLM; the numbering is remembered for parsing."""
        act = sorted(self.active(t), key=lambda e: -e.score)[: self.names]
        self.menu_ids = [e.id for e in act]
        if not act:
            return "(nothing yet: anything you see now is new)"
        lines = []
        for k, e in enumerate(act, 1):
            ago = max(0, int(t - e.last_t))
            if k <= self.full:
                st = f": {e.state}" if e.state and self.menu_state else ""
                lines.append(f"[{k}] {e.noun}{st} (seen {ago} s ago)")
            else:
                lines.append(f"[{k}] {e.noun}")
        return "\n".join(lines)

    def _storage_ok(self, e: Entry, attrs: set[str], t: float) -> bool:
        """Look-alike storage things link only with a shared colour / material or within 10 s."""
        if not self.storage_strict or e.head not in STORAGE:
            return True
        return bool((e.attrs - SIZES) & (attrs - SIZES)) or t - e.last_t <= 10

    def _new_id(self, head: str) -> str:
        self.counts[head] = self.counts.get(head, 0) + 1
        return f"{head.replace(' ', '-')}-{self.counts[head]}"

    def update(self, t: float, thing_line: str) -> Entry | None:
        """Apply one call's Thing line; returns the entry in focus (or None)."""
        for e in self.entries:
            e.score *= self.decay
        kind, key, state, name = parse_thing(thing_line)
        entry = None
        if kind == "ref":
            if 1 <= key <= len(self.menu_ids):
                cand = next(e for e in self.entries if e.id == self.menu_ids[key - 1])
                head, attrs = head_noun(name) if name else ("", set())
                attrs |= attrs_of(state)  # 'container: small and blue' → blue
                if head in HANDS:
                    kind = "none"
                elif (not head or head in GENERIC or head == cand.head
                      or (cand.head in GENERIC and cand.refs <= 2)) \
                        and not _conflict(cand.attrs, attrs) and self._storage_ok(cand, attrs, t):
                    entry = cand  # the pointer agrees with the name (or one of them is vague)
                    if cand.head in GENERIC and head and head not in GENERIC:
                        cand.noun, cand.head, cand.attrs = name, head, attrs  # fresh vague entry, now named
                        # (an established vague entry is not renamed: dev21 merged a food item
                        # into the cutting board that way)
                    self.stats["ref"] += 1
                else:  # name or colour says it is something else: never trust the pointer alone
                    self.stats["ref_vetoed"] += 1
                    kind, key = "new", name
            else:
                self.stats["bad_ref"] += 1
                if name:
                    kind, key = "new", name
        if kind == "new":
            head, attrs = head_noun(key)
            attrs |= attrs_of(state)
            if head in HANDS:
                kind, head = "none", ""
            if head:
                pool = self.entries if self.revive and head not in STORAGE else self.active(t)
                same = [e for e in pool if e.head == head and not _conflict(e.attrs, attrs)
                        and self._storage_ok(e, attrs, t)]
                if same:  # FOLIO matcher: same head noun, no colour / material conflict
                    entry = max(same, key=lambda e: e.last_t)
                    self.stats["merged_new"] += 1
                else:
                    entry = Entry(self._new_id(head), key, head, attrs, state, t, t)
                    self.entries.append(entry)
                    self.stats["new"] += 1
        if kind not in ("ref", "new"):
            self.stats[kind] += 1
        if entry is not None:
            entry.score += 1
            entry.refs += 1
            entry.last_t = t
            if state:
                entry.state = state
            entry.history.append((t, state or entry.state))
        return entry
