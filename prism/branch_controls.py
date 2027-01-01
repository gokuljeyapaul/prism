"""Deterministic controls only. No access to hidden outcomes or the judge."""

import re

from .branch import FIRST, LAST, Greedy, add, ledger, value
from .core import Candidate, ReasoningEngine


class Lookahead:
    """One public rule parser and one Bellman backup across all objectives."""

    @staticmethod
    def candidates(case, active):
        facts = ledger(active)
        if sum(k in facts for k in FIRST) == 1:
            yield from Greedy.candidates(case, active)
            return
        locks = dict(re.findall(r"([ABC]) disables ([XYZ])", case.task))
        for start in FIRST:
            allowed = [facts[k] for k in LAST if k != locks.get(start)]
            worst = min(
                max(
                    value(case.name, add(facts[start], facts[shock], move))
                    for move in allowed
                )
                for shock in "PQ"
            )
            yield Candidate(
                start,
                {},
                {"legal": bool(allowed)},
                list(active),
                "Worst after recourse",
                rank=(worst, -ord(start)),
            )


def symbolic_action(view, planner):
    adapter = Lookahead if planner else Greedy
    return ReasoningEngine.snapshot(adapter, view.case, view.history).decide()["action"]
