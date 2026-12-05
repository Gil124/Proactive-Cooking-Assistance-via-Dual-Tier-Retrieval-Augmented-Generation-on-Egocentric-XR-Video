"""FU28: branch-aware omission / order alerts from K1's own rules (k2/EXPERIMENTS.md FU28). CPU, oracle labels, K1 only.

Valid paths: K1's 7 source recipes in NEXT order, plus one-node swaps to another parent of the same REQUIRES rule
(cross-recipe branches). Alert rules at each step s: naive (any REQUIRES parent unseen, FU12's), edge groups (per rule,
none of s's own parents under it seen), role groups (per rule, none of the rule's parents anywhere in K1 seen; primary).
Real-omission deletions: removing a step that is the only role member seen before a later step needing it.
Writes results/fusion/fu28_branches.md. Usage: uv run python scripts/fusion/fu28_branches.py
"""
import collections
import json
from pathlib import Path

G = json.loads(Path("../k1/data/k1/graph.final.json").read_text())
NAME = {n["node_id"]: n["canonical_action"] for n in G["nodes"]}
REQ = [(NAME[e["from_node_id"]], NAME[e["to_node_id"]], e["properties"]["rule_id"]) for e in G["edges"] if e["edge_type"] == "REQUIRES"]
PAR = collections.defaultdict(lambda: collections.defaultdict(set))  # child → rule → its own parents
ROLE = collections.defaultdict(set)  # rule → every parent under it anywhere
for p, c, r in REQ:
    PAR[c][r].add(p)
    ROLE[r].add(p)


def recipe_paths():
    nxt = collections.defaultdict(dict)
    for e in G["edges"]:
        if e["edge_type"] == "NEXT":
            nxt[e["source_recipe_id"]][NAME[e["from_node_id"]]] = NAME[e["to_node_id"]]
    out = {}
    for rid in G["branch_labels"]:
        m = nxt.get(rid, {})
        heads = set(m) - set(m.values())
        assert len(heads) <= 1, (rid, heads)
        path, n = [], next(iter(heads)) if heads else None
        while n is not None:
            path.append(n)
            n = m.get(n)
        out[rid] = path
    return out


def alerts(path, rule):
    seen, out = set(), []
    for s in path:
        for r, own in PAR[s].items():
            if rule == "naive":
                miss = own - seen
            elif rule == "edge groups":
                miss = own if not own & seen else set()
            else:
                miss = ROLE[r] if not ROLE[r] & seen else set()
            if miss:
                out.append((s, r, tuple(sorted(miss))))
        seen.add(s)
    return out


def main():
    base = recipe_paths()
    valid = {f"{rid} (recipe)": p for rid, p in base.items()}
    for rid, p in base.items():
        for i, n in enumerate(p):
            for r in [r for r, ms in ROLE.items() if n in ms]:
                for m in sorted(ROLE[r] - set(p)):
                    valid[f"{rid}: {n} → {m}"] = p[:i] + [m] + p[i + 1:]
    rules = ("naive", "edge groups", "role groups")
    L = ["# FU28: branch-aware omission / order alerts from K1's rules (K1 k1-final; oracle labels, no perception)", "",
         f"{len(base)} recipe paths ({', '.join(f'{k} {len(v)}' for k, v in base.items())} steps), {len(valid) - len(base)} "
         f"one-node swaps within a REQUIRES rule's role; {len(REQ)} REQUIRES edges, {len(ROLE)} rules: "
         + "; ".join(f"{r}: {', '.join(sorted(ms))}" for r, ms in sorted(ROLE.items())) + ".", "",
         "| Rule | valid paths with an alert (of %d) | alerts on valid paths (all false) | real-omission deletions alerted |" % len(valid),
         "|---|---|---|---|"]
    res = {}
    for rule in rules:
        bad = {k: alerts(p, rule) for k, p in valid.items()}
        hit = tot = 0
        for p in valid.values():
            for i in range(len(p)):
                q = p[:i] + p[i + 1:]
                for j, s in enumerate(p[i + 1:], i + 1):
                    for r in PAR[s]:
                        before, after = set(p[:j]), set(p[:j]) - {p[i]}
                        if ROLE[r] & before and not ROLE[r] & after:
                            tot += 1
                            hit += any(a[0] == s and a[1] == r for a in alerts(q, rule))
        res[rule] = (bad, hit, tot)
        L.append(f"| {rule} | {sum(bool(b) for b in bad.values())} | {sum(len(b) for b in bad.values())} | {hit} / {tot} |")
    bad, hit, tot = res["role groups"]
    met = not any(bad.values()) and hit == tot
    L += ["", f"Rule (EXPERIMENTS.md FU28, fixed before): role groups raise 0 alerts on every valid path and alert on every "
          f"real-omission deletion: {'met' if met else 'not met'}.", "", "Valid paths that still alert under role groups (K1 data gaps):"]
    L += [f"- {k}: {s} needs {r} from {', '.join(m)}" for k, b in bad.items() for s, r, m in b] or ["- none"]
    L += ["", "Under the naive rule (FU12's), for comparison, the first 12 false alerts:"]
    L += [f"- {k}: {s} needs {r}: missing {', '.join(m)}" for k, b in list(res["naive"][0].items()) for s, r, m in b][:12]
    Path("results/fusion/fu28_branches.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
