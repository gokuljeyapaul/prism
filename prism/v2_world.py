"""PRISM Challenges v2 public mechanics and private realization. No model access to the draw."""

from dataclasses import dataclass
from random import Random

from . import v2_festival, v2_transit
from .branch import ledger
from .core import Case, Event, ReasoningEngine

STARTS, SHOCKS, MOVES = "ABC", "PQ", "XYZ"
DOMAINS = {}


def register(key, domain):
    if key in DOMAINS:
        raise ValueError("duplicate domain")
    DOMAINS[key] = domain


register("transit", v2_transit)
register("festival", v2_festival)


@dataclass(frozen=True)
class Episode:
    domain: str
    seed: int
    starts: tuple
    shocks: tuple
    moves: tuple
    shock: str

    def view(self):
        d = DOMAINS[self.domain]
        events = []
        rng = Random(self.seed ^ 0xACE)
        old = rng.choice(STARTS)
        obsolete = self.starts[(STARTS.index(old) + 1) % 3]
        events.append(Event("old", {old: obsolete}))
        for k, v in zip(
            STARTS + SHOCKS + MOVES, self.starts + self.shocks + self.moves, strict=True
        ):
            events.append(Event(k, {k: v}, replaces=("old",) if k == old else ()))
        rng.shuffle(events)
        return ReasoningEngine.snapshot(
            None, Case(self.domain, d.RULES, {}, []), events
        )


class World:
    def __init__(self, episode):
        self.episode = episode
        self.actions = ""
        self.state = None

    def step(self, action):
        t = self.episode
        d = DOMAINS[t.domain]
        if len(self.actions) == 2:
            raise RuntimeError("terminal")
        menu = MOVES if self.actions else STARTS
        if not isinstance(action, str) or len(action) != 1 or action not in menu:
            raise ValueError("illegal action")
        if not self.actions:
            self.state = d.after(
                t.starts[STARTS.index(action)], t.shocks[SHOCKS.index(t.shock)]
            )
        else:
            self.state = d.finish(self.state, t.moves[MOVES.index(action)])
        self.actions += action
        return {"shock": t.shock, "state": list(self.state)}


def pairs(view):
    return ledger(view.active())


def balance(view, a, s):
    x = pairs(view)
    return DOMAINS[view.case.name].after(x[a], x[s])


def verify(view, plan):
    """Evaluate only a submitted policy, never search for missing moves."""
    if len(plan) != 3 or any(
        c not in m for c, m in zip(plan, (STARTS, MOVES, MOVES), strict=True)
    ):
        raise ValueError("illegal plan")
    d = DOMAINS[view.case.name]
    x = pairs(view)
    return [
        d.utility(d.finish(d.after(x[plan[0]], x[s]), x[m]))
        for s, m in zip(SHOCKS, plan[1:], strict=True)
    ]


def rank(scores):
    return min(scores), sum(scores)


def choose(view, plans):
    scores = [verify(view, p) for p in plans]
    idx = max(range(len(plans)), key=lambda i: rank(scores[i]))
    return {"scores": scores, "chosen": plans[idx]}
