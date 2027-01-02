"""Domain-blind router. Only public evidence and public calculators enter here."""

from itertools import combinations
from random import Random

LABELS = "ABCDEF"
PAIRS = ("FG", "FC", "GC")
SETTINGS = dict(seed=42, temperature=0, repeat_penalty=1.0)
HEADER = """Maximize gain minus cost among feasible options. All quantities are integers.
"""
TASK = "Give your best and second-best options as two distinct letters, best first."
ROUTE = """Select two aids that together best help you solve this. F checks feasibility (1=yes), G calculates gain, C calculates cost. Reply with a pair code: """
GRAMMAR = "root ::= " + " | ".join(f'"{a}" [{LABELS.replace(a, "")}]' for a in LABELS)
ROUTER = 'root ::= "FG" | "FC" | "GC"'


def tools(values, pair):
    return "\n".join(
        name + " A-F: " + " ".join(str(int(v["FGC".index(name)])) for v in values)
        for name in pair
    )


def check(values, proposal):
    legal = [a for a in proposal if values[LABELS.index(a)][0]]

    def score(a):
        _, g, c = values[LABELS.index(a)]
        return g - c

    return max(legal, key=score, default=None)


def solve(evidence, values, infer, seed):
    prefix = HEADER + evidence + "\n"
    order = list(PAIRS)
    Random(seed).shuffle(order)
    selector = infer(prefix + ROUTE + ", ".join(order), ROUTER)
    selected = selector["text"]
    if selected not in PAIRS:
        raise ValueError(selected)
    arms = {}
    for k in ("direct", *order):
        aid = "" if k == "direct" else tools(values, k) + "\n"
        call = infer(prefix + aid + TASK, GRAMMAR)
        p = call["text"]
        if len(p) != 2 or len(set(p)) != 2 or not set(p) <= set(LABELS):
            raise ValueError(p)
        arms[k] = dict(call=call, first=p[0], checked=check(values, p))
    return dict(selector=selector, arms=arms)


def controls(values):
    return [check(values, p) for p in combinations(LABELS, 2)]
