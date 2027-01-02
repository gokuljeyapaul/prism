"""Fae pond gardens. All lengths are in the same unit."""

from random import Random


def value(row):
    width, height, side = row
    fits = min(width, height) >= side + 2
    return fits, width * height - side**2, 2 * (width + height) + 4 * side


def judge(row):
    w, h, s = row
    # Measure center-to-edge clearances and partition the land into strips.
    horizontal, vertical = (w - s) / 2, (h - s) / 2
    fits = horizontal >= 1 and vertical >= 1
    land = (w - s) * h + (h - s) * s
    fence = sum((w, h, w, h, s, s, s, s))
    return fits, land, fence


def draw(seed):
    rng = Random(seed)
    while True:
        rows = tuple(
            tuple(rng.randint(low, low + 3) for low in (6, 6, 3)) for _ in range(6)
        )
        if len({(min(w, h), max(w, h), s) for w, h, s in rows}) < 6:
            continue
        scores = [gain - cost for fits, gain, cost in map(value, rows) if fits]
        if len(scores) >= 2 and scores.count(max(scores)) == 1:
            return rows


def describe(rows):
    rules = (
        "Fae gardens. W H S means a W×H plot with a centered, aligned S×S pond. "
        "Require ≥1 unit clearance on every side. "
        "Gain is land area. Cost is both perimeters combined."
    )
    return "\n".join(
        [rules, *(f"{label} {w} {h} {s}" for label, (w, h, s) in zip("ABCDEF", rows))]
    )
