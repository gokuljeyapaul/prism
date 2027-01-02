"""PRISM Challenges track. Only the visible Case and Events cross the policy boundary."""

from dataclasses import dataclass
from itertools import product
from random import Random

from .core import Candidate, Case, Event, ReasoningEngine

FIRST, LAST = "ABC", "XYZ"
DEV = "kits"
TRANSFER = ("mural", "tuning")
# Tasks are data. None has a candidate generator or a learned transition model.
GOALS = {
    DEV: "Assemble kits. Maximize min(x,y).",
    "mural": "Fit a mural. Maximize area x*y.",
    "tuning": "Calibrate a console. Maximize -(|x-12|+|y-12|), i.e. get both dials close to 12.",
}
RULES = (
    " Each pair is (x,y). A correction replaces the named source even if the old "
    "source arrives later. A copy is not a new change. Each move adds its pair once."
)
PLAN = (
    " Pick A/B/C to lock a starting pair. Either shock P or Q is then added. "
    "After seeing which, pick X/Y/Z to add. Maximize the WORST of the two "
    "final scores, assuming you choose the best move separately after each shock."
)
FINISH = (
    " Your starting pair is locked. Add the observed shock, then add ONE of X/Y/Z "
    "to maximize final score. Ignore unchosen starts."
)


@dataclass(frozen=True)
class Trial:
    goal: str
    offers: tuple
    shocks: tuple
    moves: tuple
    stale: int
    obsolete: tuple
    outcome: int
    order: tuple
    blocked: str


def add(*pairs):
    return tuple(map(sum, zip(*pairs, strict=True)))


def value(goal, pair):
    x, y = pair
    if goal == DEV:
        return min(x, y)
    if goal == "mural":
        return x * y
    if goal == "tuning":
        return -sum(abs(n - 12) for n in pair)
    raise ValueError(goal)


def draw(goal, seed):
    rng = Random(seed)
    offers = tuple(rng.sample(list(product(range(7, 18), repeat=2)), 3))
    # Development uses only improvements. Transfer adds competing costs.
    moves = [(0, 0), (rng.randint(2, 6), 0), (0, rng.randint(2, 6))]
    if goal != DEV:
        moves[1] = (moves[1][0], -rng.randint(1, 3))
        moves[2] = (-rng.randint(1, 3), moves[2][1])
    rng.shuffle(moves)
    return Trial(
        goal,
        offers,
        ((-rng.randint(1, 4), 0), (0, -rng.randint(1, 4))),
        tuple(moves),
        rng.randrange(3),
        (rng.randint(7, 21), rng.randint(7, 21)),
        rng.randrange(2),
        tuple(rng.sample(range(5), 5)),
        "".join(rng.sample(LAST, 3)) if goal == "tuning" else "",
    )


class BranchWorld:
    """Commitment discards the other two starts. No counterfactual enters the next view."""

    def __init__(self, trial):
        self.trial = trial
        self.actions = ""
        self.state = None

    def menu(self):
        if len(self.actions) == 2:
            return ""
        if not self.actions:
            return FIRST
        locked = self.trial.blocked
        return LAST.replace(locked[FIRST.index(self.actions)], "") if locked else LAST

    def agent(self):
        if len(self.actions) == 2:
            raise RuntimeError("terminal")
        t = self.trial
        events = []
        for i, key in enumerate(FIRST):
            if self.actions and self.actions != key:
                continue
            if i == t.stale:
                events.append(Event("old", {key: t.obsolete}))
                events.append(Event("copy", {key: t.obsolete}, parents=("old",)))
            events.append(
                Event(
                    key, {key: t.offers[i]}, replaces=("old",) if i == t.stale else ()
                )
            )
        events = [events[i] for i in t.order if i < len(events)]
        for i, key in enumerate("PQ"):
            if not self.actions or i == t.outcome:
                events.append(Event(key, {key: t.shocks[i]}))
        events.extend(
            Event(k, {k: v})
            for k, v in zip(LAST, t.moves, strict=True)
            if not self.actions or k in self.menu()
        )
        task = GOALS[t.goal] + RULES + (FINISH if self.actions else PLAN)
        if t.blocked and not self.actions:
            task += (
                " Locks: "
                + ", ".join(
                    f"{k} disables {v}" for k, v in zip(FIRST, t.blocked, strict=True)
                )
                + "."
            )
        if self.actions:
            task = task.replace("X/Y/Z", "/".join(self.menu()))
        return ReasoningEngine.snapshot(Greedy, Case(t.goal, task, {}, []), events)

    def step(self, action):
        t = self.trial
        if len(self.actions) == 2:
            raise RuntimeError("terminal")
        menu = self.menu()
        if not isinstance(action, str) or len(action) != 1 or action not in menu:
            raise ValueError("illegal move")
        if self.actions:
            self.state = add(self.state, t.moves[LAST.index(action)])
        else:
            self.state = add(t.offers[FIRST.index(action)], t.shocks[t.outcome])
        self.actions += action
        return self.state


def ledger(active):
    from .core import roots

    return {
        k: v
        for event in active.values()
        if roots(active, event.id) and not event.parents
        for k, v in event.data.items()
    }


def partial(engine):
    # Expose after-shock balances only. No evaluation, final pairs, ranks or actions.
    facts = ledger(engine.active())
    return {
        a + b: add(facts[a], facts[b])
        for a in FIRST
        if a in facts
        for b in "PQ"
        if b in facts
    }


class Greedy:
    """One generic one-step policy. No lookahead through the second move."""

    @staticmethod
    def candidates(case, active):
        facts = ledger(active)
        starts = [a for a in FIRST if a in facts]
        final = len(starts) == 1
        for key in LAST if final else starts:
            if key not in facts:
                continue
            base = facts[starts[0]] if final else facts[key]
            shift = facts[key] if final else (0, 0)
            scores = [
                value(case.name, add(base, facts[b], shift)) for b in "PQ" if b in facts
            ]
            yield Candidate(
                key,
                {},
                {"observed": bool(scores)},
                list(active),
                "Immediate security value",
                rank=(min(scores), -ord(key)),
            )


def prompt(engine, aided):
    lines = [engine.case.task]
    for e in engine.history:
        ((key, (x, y)),) = e.data.items()
        note = " replaces old" if e.replaces else " of old" if e.parents else ""
        lines.append(f"{e.id}{note}: {key}=({x},{y})")
    if aided:
        lines.append(
            "PRISM reconciled balances before final move (start + shock only):"
        )
        lines.extend(f"{k}=({x},{y})" for k, (x, y) in partial(engine).items())
    return "\n".join(lines)
