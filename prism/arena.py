"""Staged decision experiments. Only a snapshot crosses into the agent."""

from dataclasses import dataclass
from types import SimpleNamespace
from typing import Protocol

from . import cameras, eval_gpu, eval_memory, eval_press, evidence, gpu, memory, press
from .core import ReasoningEngine
from .judges import CameraJudge, MillJudge

LEVELS = ("easy", "medium", "hard")


class SimulationWorld(Protocol):
    def reset(self, seed: int = 0): ...
    def available_actions(self) -> dict: ...
    def step(self, action: dict): ...
    def is_terminal(self) -> bool: ...
    def evaluate(self, trajectory: list[dict]) -> list[dict]: ...


@dataclass(frozen=True)
class Spec:
    world: str
    variant: str = "base"
    seed: int = 0
    difficulty: str = "medium"
    skin: str | None = None
    split: str = "development"


class World:
    def __init__(self, adapter, judge, skins, *, name=None):
        self.name = name
        self.adapter = adapter
        self.judge = judge
        self.skins = skins
        self.variants = list(adapter.cases())
        self.title = adapter.cases()["base"].name
        self.plugin = SimpleNamespace(candidates=adapter.candidates)
        if hasattr(adapter, "explain"):
            self.plugin.explain = adapter.explain
        if hasattr(adapter, "sanitize"):
            self.plugin.sanitize = adapter.sanitize
        self.settings = ("base", "medium", {})

    def generate(
        self, seed=0, difficulty="medium", parameters=None, variant="generated"
    ):
        parameters = dict(parameters or {})
        if difficulty not in LEVELS:
            raise ValueError("Unknown difficulty")
        self.seed = seed
        self.settings = (variant, difficulty, parameters)
        self._case = (
            self.adapter.generate(seed, difficulty, parameters)
            if variant == "generated"
            else self.adapter.cases()[variant]
        )
        self.index = 0
        self.trajectory = []
        if not self._case.stages:
            raise ValueError("Missing observations")
        seen = set()
        for stage in self._case.stages:
            if not stage:
                raise ValueError("Empty stage")
            for event in stage:
                if event.id in seen:
                    raise ValueError("Duplicate event")
                seen.add(event.id)
        return self.agent()

    def reset(self, seed=0):
        variant, difficulty, params = self.settings
        return self.generate(seed, difficulty, params, variant)

    @property
    def length(self):
        return len(self._case.stages)

    def available_actions(self):
        return self._case.schema.copy()

    def agent(self, index=None):
        index = self.index if index is None else index
        if not 0 <= index < self.length or index > self.index:
            raise IndexError("Stage unavailable")
        events = [e for group in self._case.stages[: index + 1] for e in group]
        return ReasoningEngine.snapshot(self.plugin, self._case, events)

    def is_terminal(self):
        return self.index >= self.length

    def step(self, action):
        if self.is_terminal():
            raise ValueError("Episode ended")
        self.trajectory.append(action)
        self.index += 1
        return None if self.is_terminal() else self.agent()

    def verdict(self, index, answer):
        agent = self.agent(index)
        gold = self.judge.gold(agent.case, agent.history)
        errors = self.judge.errors(agent.case, agent.history, answer)
        if not answer:
            errors = [*errors, "invalid_response"]
        return dict(gold=gold, errors=errors, passed=not errors)

    def evaluate(self, trajectory):
        if len(trajectory) > len(self.trajectory):
            raise ValueError("Unplayed decisions")
        return [self.verdict(i, a) for i, a in enumerate(trajectory)]


class Registry:
    def __init__(self):
        self.plugins = {}

    def register(self, name, adapter, judge, skins=()):
        if name in self.plugins:
            raise ValueError("Duplicate registration")
        self.plugins[name] = (adapter, judge, skins)

    def create(self, name):
        return World(*self.plugins[name], name=name)

    def start(self, spec):
        w = self.create(spec.world)
        w.generate(
            spec.seed,
            spec.difficulty,
            {"skin": spec.skin} if spec.skin else {},
            spec.variant,
        )
        return w


registry = Registry()
registry.register("press", press, eval_press, ("payment", "shipment", "booking"))
registry.register("memory", memory, eval_memory, ("workplace", "dataset"))
registry.register("evidence", evidence, MillJudge)
registry.register("cameras", cameras, CameraJudge)
registry.register("gpu", gpu, eval_gpu)


def dataset():
    for name in registry.plugins:
        yield Spec(name, split="original")
        for n in range(10):
            yield Spec(name, "generated", 1000 + n, LEVELS[n % 3], split="variation")
        for i, skin in enumerate(registry.create(name).skins):
            for j in range(2):
                yield Spec(
                    name, "generated", 2000 + 2 * i + j, LEVELS[j + 1], skin, "transfer"
                )
