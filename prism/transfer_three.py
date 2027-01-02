"""Moonforge converts dust into runes and stores the residue."""

from random import Random


def draw(seed):
    rng = Random(seed)
    while True:
        rows = tuple(
            (
                rng.randint(8, 24),
                rng.randint(3, 7),
                rng.randint(3, 9),
                rng.randint(0, 5),
            )
            for _ in range(6)
        )
        if any(value(row)[0] for row in rows):
            return rows


def describe(rows):
    rules = (
        "Moonforge: dust, dust per rune, price, bin capacity. "
        "Make maximum whole runes. Leftovers must fit bin. "
        "Gain = runes × price. Cost = runes + leftovers²."
    )
    return (
        rules
        + "\n"
        + "\n".join(
            f"{label} " + " ".join(map(str, row)) for label, row in zip("ABCDEF", rows)
        )
    )


def value(row):
    dust, size, price, capacity = row
    runes, leftover = divmod(dust, size)
    return leftover <= capacity, runes * price, runes + leftover**2


def judge(row):
    remaining, portion, payout, limit = row
    gain = cost = 0
    while remaining >= portion:
        remaining -= portion
        gain += payout
        cost += 1
    cost += remaining * remaining
    return remaining <= limit, gain, cost
