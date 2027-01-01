from __future__ import annotations

from dataclasses import asdict, dataclass, field


@dataclass(frozen=True)
class Event:
    id: str
    data: dict
    issued_at: str = ""
    received_at: str = ""
    kind: str = "primary"
    parents: tuple[str, ...] = ()
    replaces: tuple[str, ...] = ()


@dataclass
class Candidate:
    action: str
    facts: dict
    checks: dict[str, bool]
    support: list[str]
    reason: str
    rank: tuple = ()
    uncertain: bool = False


@dataclass
class Case:
    name: str
    task: str
    schema: dict[str, str]
    stages: list[list[Event]]
    audience: str = "public"
    purpose: str = "decision"
    patterns: dict[str, str] = field(default_factory=dict)
    guidance: str = ""


def roots(active, key, path=()):
    if key not in active or key in path:
        return set()
    parents = active[key].parents
    if not parents:
        return {key}
    branches = [roots(active, p, path + (key,)) for p in parents]
    return set.union(*branches) if all(branches) else set()


@dataclass
class Decision:
    action: str
    facts: dict
    uncertain: bool
    reason: str

    def output(self):
        return dict(
            action=self.action,
            **self.facts,
            uncertain=self.uncertain,
            reason=self.reason,
        )


class ReasoningEngine:
    def __init__(self, adapter, case_id="base"):
        self.adapter = adapter
        self.reset(case_id)

    def reset(self, case_id="base"):
        self.case = self.adapter.cases()[case_id]
        self.history = []
        self.stage = 0
        self.next()

    def observe(self, event: Event):
        if any(e.id == event.id for e in self.history):
            raise ValueError("Source IDs must be unique")
        self.history.append(event)

    def next(self):
        if self.stage < len(self.case.stages):
            for event in self.case.stages[self.stage]:
                self.observe(event)
            self.stage += 1
        return self

    def visible_history(self):
        return [asdict(e) for e in self.history]

    def active(self):
        removed = {k for e in self.history for k in e.replaces}
        return {
            e.id: e
            for e in sorted(self.history, key=lambda x: x.issued_at)
            if e.id not in removed
        }

    def assess(self):
        active = self.active()
        return dict(
            sources={
                e.id: sorted(roots(active, e.id)) if e.id in active else "superseded"
                for e in sorted(self.history, key=lambda x: x.issued_at)
            },
            hypotheses=[
                dict(asdict(c), viable=all(c.checks.values()))
                for c in self.adapter.candidates(self.case, active)
            ],
        )

    def decide(self, model=None, mode="prism"):
        if model:
            return model.run(self, mode)["answer"]
        valid = [
            c
            for c in self.adapter.candidates(self.case, self.active())
            if all(c.checks.values())
        ]
        if valid:
            best = max(valid, key=lambda c: c.rank)
            tied = [c for c in valid if c.rank == best.rank]
            if all((c.action, c.facts) == (best.action, best.facts) for c in tied):
                return Decision(
                    best.action, best.facts, best.uncertain, best.reason
                ).output()
        return Decision(
            "abstain",
            {},
            True,
            "Conflicting feasible actions or no consistent world. Seek evidence.",
        ).output()

    @classmethod
    def snapshot(cls, plugin, case, history):
        from copy import deepcopy
        from dataclasses import replace

        engine = cls.__new__(cls)
        engine.adapter = plugin
        engine.case = deepcopy(replace(case, stages=[]))
        engine.history = deepcopy(history)
        engine.stage = 0
        return engine

    def explain(self, answer):
        explain = getattr(self.adapter, "explain", None)
        return explain(self.active(), answer) if explain else []

    def claims(self):
        return [
            asdict(Claim(e.id, key, value, self.case.audience, self.case.purpose))
            for e in self.active().values()
            for key, value in e.data.items()
        ]


@dataclass(frozen=True)
class Claim:
    source_id: str
    field: str
    value: object
    audience: str
    purpose: str
