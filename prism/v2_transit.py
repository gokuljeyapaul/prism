"""Fictional ferry dispatch with one-way berth substitution."""

from random import Random

TITLE = "Kestrel Sound ferry dispatch"
RULES = (
    "Pairs list express and standard berths. Start supplies capacity. Subtract shock "
    "bookings componentwise, keeping negative balances. Add any relief ferry's "
    "capacity componentwise. Each spare express berth then covers one standard "
    "shortfall, never the reverse. For final balances (e,s) before substitution, "
    "maximize score = -3*max(0,-e) - max(0,-s-max(0,e))."
)

Pair = tuple[int, int]


def draw(seed: int) -> tuple[tuple[Pair, ...], ...]:
    rng = Random(seed)
    starts = tuple(rng.sample([(e, s) for e in range(2, 10) for s in range(4, 11)], 3))
    shocks = [
        (rng.randint(10, 14), rng.randint(5, 9)),
        (rng.randint(5, 9), rng.randint(16, 20)),
    ]
    moves = [
        (rng.randint(5, 6), rng.randint(0, 2)),
        (rng.randint(2, 4), rng.randint(3, 6)),
        (rng.randint(0, 1), rng.randint(7, 10)),
    ]
    rng.shuffle(shocks)
    rng.shuffle(moves)
    return starts, tuple(shocks), tuple(moves)


def after(start: Pair, shock: Pair) -> Pair:
    return start[0] - shock[0], start[1] - shock[1]


def finish(state: Pair, move: Pair) -> Pair:
    return state[0] + move[0], state[1] + move[1]


def utility(final: Pair) -> int:
    express, standard = final
    return -3 * max(0, -express) - max(0, -standard - max(0, express))


def judge(start: Pair, shock: Pair, move: Pair) -> int:
    """Board express bookings first, then use all remaining space."""
    express_capacity = start[0] + move[0]
    boarded_express = min(express_capacity, shock[0])
    remaining = express_capacity + start[1] + move[1] - boarded_express
    boarded_standard = min(remaining, shock[1])
    return 3 * (boarded_express - shock[0]) + boarded_standard - shock[1]
