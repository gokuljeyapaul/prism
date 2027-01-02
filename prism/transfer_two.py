"""Twin beacons on the fictional moon Luma."""

from random import Random


def draw(seed):
    rng = Random(seed)
    rows = []
    for _ in range(6):
        a, c = rng.randint(1, 5), rng.randint(1, 5)
        b, d = a + rng.randint(1, 5), c + rng.randint(1, 5)
        rows.append((a, b, c, d))
    return tuple(rows)


def describe(rows):
    rules = (
        "Luma beacons shine on integer ticks a-b and c-d inclusive. "
        "Require at least two shared ticks. Gain sums shared tick numbers. "
        "Cost counts ticks lit by exactly one beacon."
    )
    return "\n".join(
        [rules]
        + [
            f"{label} " + " ".join(map(str, row))
            for label, row in zip("ABCDEF", rows, strict=True)
        ]
    )


def value(row):
    a, b, c, d = row
    first, last = max(a, c), min(b, d)
    shared = max(0, last - first + 1)
    gain = shared * (first + last) // 2
    cost = (b - a + 1) + (d - c + 1) - 2 * shared
    return shared >= 2, gain, cost


def judge(row):
    a, b, c, d = row
    left = set(range(a, b + 1))
    right = set(range(c, d + 1))
    both = left & right
    return len(both) >= 2, sum(both), len(left ^ right)
