"""Lantern Festival's nightly highlights broadcast."""

from random import Random

TITLE = "Lantern Festival highlights"
RULES = (
    "Pairs count (concert clips, interview clips). Start with the chosen archive. "
    "Add the shock pair componentwise, then replace negative counts with zero. "
    "Add the chosen crew's pair componentwise. Every clip earns one point. "
    "Each disjoint bundle of two concert clips and one interview earns six extra. "
    "Make as many bundles as possible. Maximize the total score."
)

Pair = tuple[int, int]


_ARCHIVES = [(c, i) for c in range(3, 12) for i in range(2, 8) if 11 <= c + i <= 15]
_SHOCKS = [(c, i) for c in range(-7, 4) for i in range(-5, 3) if -5 <= c + i <= -2]
_CREWS = [(c, i) for c in range(8) for i in range(6) if 5 <= c + i <= 7]


def draw(seed: int) -> tuple[tuple[Pair, ...], ...]:
    rng = Random(seed)
    starts = tuple(rng.sample(_ARCHIVES, 3))
    shocks = tuple(rng.sample(_SHOCKS, 2))
    moves = tuple(rng.sample(_CREWS, 3))
    return starts, shocks, moves


def after(start: Pair, shock: Pair) -> Pair:
    return max(0, start[0] + shock[0]), max(0, start[1] + shock[1])


def finish(state: Pair, move: Pair) -> Pair:
    return state[0] + move[0], state[1] + move[1]


def utility(final: Pair) -> int:
    concerts, interviews = final
    return concerts + interviews + 6 * min(concerts // 2, interviews)


def judge(start: Pair, shock: Pair, move: Pair) -> int:
    """Score complete bundles first, then count the remaining singles."""
    concerts, interviews = (
        added + (max(0, stock + change))
        for stock, change, added in zip(start, shock, move)
    )
    score = 0
    while concerts >= 2 and interviews:
        concerts -= 2
        interviews -= 1
        score += 9
    return score + concerts + interviews
