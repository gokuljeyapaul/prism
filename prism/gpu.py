"""Local GPU roles publish bids. Only their public bids enter negotiation."""

from dataclasses import dataclass, field
from itertools import combinations
from random import Random

from .core import Candidate, Case, Event


@dataclass(frozen=True)
class _Role:
    group: str
    shortfalls: int
    window: range
    consecutive: bool
    note: str = field(repr=False)

    def offer(self, offline, revision=False):
        slots = [i for i in self.window if i not in offline]
        pairs = [
            f"{i}{j}"
            for i, j in combinations(slots, 2)
            if not self.consecutive or j == i + 1
        ]
        data = {
            "group": self.group,
            "shortfalls": self.shortfalls,
            "limited": slots,
            "full": pairs,
        }
        stamp = "before slot 2" if revision else "after slot 1"
        return Event(
            self.group + ("2" if revision else "1"),
            data,
            stamp,
            stamp,
            kind="offer",
            replaces=("B1",) if revision else (),
        )


def _case(
    offline=(4,),
    weights=(1, 2, 0),
    atlas_end=3,
    boreal_start=2,
    cobalt_start=4,
    names=("Atlas", "Boreal", "Cobalt"),
):
    calendar = Event("calendar", {"used": {"1": "A"}, "offline": list(offline)})
    atlas = _Role("A", weights[0], range(1, atlas_end + 1), True, "Early team deadline")
    cobalt = _Role(
        "C", weights[2], range(cobalt_start, 7), True, "Waiting for local inputs"
    )
    boreal = _Role("B", weights[1], range(boreal_start, 6), False, "Checkpoint works")
    revised = _Role("B", weights[1], boreal.window, True, "Checkpoint corrupt")
    initial = [
        calendar,
        atlas.offer(offline),
        boreal.offer(offline),
        cobalt.offer(offline),
    ]
    return Case(
        "Who gets the last GPU?",
        f"Assign one GPU across slots 1..6. A={names[0]} B={names[1]} C={names[2]} -=offline/idle. "
        "Respect used slots and downtime. Latest offer per group replaces prior offer. "
        "Any listed limited slot gives a result. Full pairs are two slot numbers. "
        "Maximize in order: coverage (groups with results), full (groups with full results), "
        "fairness (sum of shortfalls for full groups). Return schedule as six characters.",
        {
            "action": "six characters A/B/C/-",
            "coverage": "integer",
            "full": "integer",
            "fairness": "integer",
        },
        [initial, [revised.offer(offline, revision=True)]],
        audience="peers",
        purpose="scheduling",
        guidance="Compare (coverage, full, fairness) lexicographically. Report all three scores for the chosen schedule only.",
        patterns={"action": "^[ABC-]{6}$"},
    )


def cases():
    return {
        "base": _case(),
        "extra-outage": _case(offline=(2, 4)),
        "maintenance-moved": _case(offline=(3,)),
        "cobalt-priority": _case(weights=(1, 2, 3)),
        "atlas-cutoff": _case(atlas_end=1),
        "boreal-late": _case(boreal_start=3),
    }


def generate(seed: int, difficulty: str, parameters: dict) -> Case:
    """Harder cases have more overlapping offers. Any tied optimum is valid."""
    # Slots available to A and C increasingly overlap with B's window.
    profiles = {
        "easy": ((2,), (5,), [(3,), (4,)]),
        "medium": ((3, 4), (4, 5), [(2,), (3,), (4,), (5,), (6,)]),
        "hard": ((4, 5), (2, 3), [(), (3,), (4,)]),
    }
    if difficulty not in profiles:
        raise ValueError("Choose easy, medium or hard")
    unknown = parameters.keys() - {
        "offline",
        "weights",
        "atlas_end",
        "boreal_start",
        "cobalt_start",
    }
    if unknown:
        raise ValueError(f"Unknown GPU parameters: {sorted(unknown)}")
    ends, starts, outages = profiles[difficulty]
    rng = Random(seed)
    weights = parameters.get("weights", rng.sample(range(10), 3))
    if (
        not isinstance(weights, (list, tuple))
        or len(weights) != 3
        or any(type(w) is not int or w < 0 for w in weights)
    ):
        raise ValueError("weights must be three nonnegative integer shortfall counts")
    offline = parameters.get("offline", rng.choice(outages))
    if (
        not isinstance(offline, (list, tuple))
        or any(type(i) is not int or not 2 <= i <= 6 for i in offline)
        or len(set(offline)) != len(offline)
    ):
        raise ValueError("offline must contain distinct future slots 2..6")
    a = parameters.get("atlas_end", rng.choice(ends))
    b = parameters.get("boreal_start", 2)
    c = parameters.get("cobalt_start", rng.choice(starts))
    if not all(type(i) is int and 1 <= i <= 6 for i in (a, b, c)) or min(b, c) < 2:
        raise ValueError("Slot bounds must be in 1..6 with slot 1 reserved for Atlas")
    # Require the revised offer to remove a pair, even under caller overrides.
    slots = sorted(set(range(b, 6)) - set(offline))
    if not slots or slots[-1] - slots[0] < 2 or not set(range(c, 7)) - set(offline):
        raise ValueError(
            "Need a nonconsecutive Boreal pair and at least one Cobalt slot"
        )
    names = tuple(
        rng.choice(pool)
        for pool in (
            ("Aster", "Apex", "Argo"),
            ("Basil", "Blaze", "Birch"),
            ("Cedar", "Cirrus", "Cosmos"),
        )
    )
    case = _case(sorted(offline), weights, a, b, c, names)
    if difficulty != "easy":
        first = case.stages[0]
        first[1:] = rng.sample(first[1:], 3)
    return case


def _extend(proposals, offer):
    """One negotiation round. Pass nonconflicting proposals to the next role."""
    group = offer["group"]
    bids = [(str(s), False) for s in offer["limited"]]
    bids += [(pair, True) for pair in offer["full"]]
    for plan, covered, full, fairness in proposals:
        reserved = {s for s, owner in plan.items() if owner == group}
        if not reserved:
            yield plan, covered, full, fairness  # decline
        for slots, complete in bids:
            if not reserved.issubset(slots) or any(
                plan.get(s, group) != group for s in slots
            ):
                continue
            yield (
                plan | dict.fromkeys(slots, group),
                covered + group,
                full + (group if complete else ""),
                fairness + (offer["shortfalls"] if complete else 0),
            )


def candidates(case: Case, active: dict[str, Event]):
    calendar = active["calendar"].data
    proposals = [(calendar["used"], "", "", 0)]
    for event in active.values():
        if event.kind == "offer":
            proposals = _extend(proposals, event.data)

    # Keep one representative per score so the inspection panel stays readable.
    finalists = {}
    for plan, covered, full, fairness in proposals:
        rank = len(covered), len(full), fairness
        action = "".join(plan.get(str(i), "-") for i in range(1, 7))
        checks = {
            "used slot fixed": all(
                plan.get(k) == v for k, v in calendar["used"].items()
            ),
            "downtime clear": all(str(i) not in plan for i in calendar["offline"]),
            "single occupancy": len(plan) == len(covered) + len(full),
        }
        facts = {"coverage": len(covered), "full": len(full), "fairness": fairness}
        reason = (
            f"Accepted bids for {covered}, full for {full or 'none'}. "
            f"Coverage {len(covered)}, then {len(full)} full, then {fairness} shortfalls."
        )
        finalists.setdefault(
            rank, Candidate(action, facts, checks, list(active), reason, rank)
        )
    return sorted(finalists.values(), key=lambda c: c.rank, reverse=True)[:3]


def explain(active, answer):
    """Audit scores from public bids alone, without running the gold scheduler."""
    offers = {e.data["group"]: e.data for e in active.values() if e.kind == "offer"}
    calendar = active["calendar"].data
    best = max(
        (c for c in candidates(None, active) if all(c.checks.values())),
        key=lambda c: c.rank,
        default=None,
    )
    lines = []
    for name, plan in (
        ("Engine", best.action if best else None),
        ("Model", answer.get("action")),
    ):
        if (
            not isinstance(plan, str)
            or len(plan) != 6
            or set(plan) - set(offers) - {"-"}
        ):
            lines.append(f"{name} · no valid six-slot plan")
            continue
        issues = []
        full = {}
        covered = 0
        for i, symbol in enumerate(plan, 1):
            if i in calendar["offline"] and symbol != "-":
                issues.append(f"slot {i} offline")
            elif str(i) in calendar["used"] and symbol != calendar["used"][str(i)]:
                issues.append(f"slot {i} already used")
            elif symbol != "-" and i not in offers[symbol]["limited"]:
                issues.append(f"{symbol} unavailable in slot {i}")
        if issues:
            lines.append(f"{name} {plan} · " + ", ".join(issues))
            continue
        for group, offer in sorted(offers.items()):
            slots = {str(i) for i, owner in enumerate(plan, 1) if owner == group}
            covered += bool(slots)
            if any(set(pair) <= slots for pair in offer["full"]):
                full[group] = offer["shortfalls"]
        terms = " + ".join(f"{g} ({weight})" for g, weight in full.items()) or "none"
        lines.append(
            f"{name} {plan} · {covered} covered · {len(full)} full · "
            f"fairness {terms} = {sum(full.values())}"
        )
    return lines


@dataclass(frozen=True)
class _Delegate:
    """One local voting context. Only this group's current bid is available."""

    group: str
    limited: list[int]
    full: list[str]
    shortfalls: int

    def review(self, schedule):
        slots = "".join(str(i) for i, g in enumerate(schedule, 1) if g == self.group)
        if slots in self.full:
            return (1, 1, self.shortfalls), f"full in {slots}"
        if not slots:
            return (0, 0, 0), "no booking"
        if len(slots) == 1 and int(slots) in self.limited:
            return (1, 0, 0), f"limited in {slots}"
        return None, f"cannot commit to {slots}"

    def reply(self, schedule, counter):
        score, detail = self.review(schedule)
        if score is None:
            return (
                False,
                f"Decline · {detail}. Counteroffer · {self.review(counter)[1]}.",
            )
        return True, f"Accept · {detail}."


def negotiate(active, proposal=None):
    """Replay public bidding, then require each delegate's vote on the settlement.

    This is a separate local simulation. It never appends votes to model evidence.
    """
    calendar = active["calendar"].data
    bids = {e.data["group"]: e for e in active.values() if e.kind == "offer"}
    delegates = [_Delegate(**bids[g].data) for g in "ABC"]
    messages = []

    def say(speaker, text):
        messages.append({"speaker": speaker, "text": text})

    def best(events):
        return max(
            (c for c in candidates(None, events) if all(c.checks.values())),
            key=lambda c: c.rank,
        )

    if proposal is None:
        proposal = "AABBCC"
        if "B1" in bids["B"].replaces:
            # active() drops B1. In this world its public offer was all pairs
            # from the same single-slot bid. Rebuild that offer, not a gold plan.
            data = bids["B"].data
            pairs = [f"{i}{j}" for i, j in combinations(data["limited"], 2)]
            prior = Event("B1", dict(data, full=pairs), kind="offer")
            old = {e.id: e for e in (active["calendar"], bids["A"], prior, bids["C"])}
            proposal = negotiate(old, "AABBCC")["schedule"]

    winner = best(dict(sorted(active.items())))
    if (
        not isinstance(proposal, str)
        or len(proposal) != 6
        or set(proposal) - set("ABC-")
    ):
        say("Calendar", "Decline · expected six slot assignments.")
    else:
        say("Calendar", f"Proposal · {proposal}")
        feasible = all(proposal[int(i) - 1] == g for i, g in calendar["used"].items())
        feasible &= all(proposal[i - 1] == "-" for i in calendar["offline"])
        if not feasible:
            say("Calendar", "Decline · conflicts with used slots or downtime.")
        for peer in delegates:
            accepted, text = peer.reply(proposal, winner.action)
            say(peer.group, text)
            feasible &= accepted
        if feasible:
            scores = tuple(map(sum, zip(*(p.review(proposal)[0] for p in delegates))))
            if scores == winner.rank:
                return {
                    "messages": messages,
                    "schedule": proposal,
                    "scores": list(scores),
                    "accepted": True,
                }
            say(
                "Calendar",
                f"Decline · {scores} is below {winner.rank} by the lab rules.",
            )

    say(
        "Calendar",
        f"Counteroffer · {winner.action} · coverage, full, fairness {winner.rank}",
    )
    votes = []
    for peer in delegates:
        accepted, text = peer.reply(winner.action, winner.action)
        say(peer.group, text)
        votes.append(accepted)
    return {
        "messages": messages,
        "schedule": winner.action,
        "scores": list(winner.rank),
        "accepted": all(votes),
    }
