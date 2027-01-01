"""Independent exhaustive oracle. Never imported by the agent or world."""

from itertools import product
from random import Random

from .branch import TRANSFER, draw


def table(t):
    rows = {}
    for i, j, k in product(range(3), range(2), range(3)):
        if t.blocked and t.blocked[i] == "XYZ"[k]:
            continue
        a, b = t.offers[i]
        u, v = t.shocks[j]
        m, n = t.moves[k]
        x, y = a + u + m, b + v + n
        if t.goal == "mural":
            points = x * y
        elif t.goal == "tuning":
            points = -abs(12 - x) - abs(12 - y)
        elif t.goal == "kits":
            points = min(y, x)
        else:
            raise ValueError(t.goal)
        rows.setdefault("ABC"[i] + str(j), {})["XYZ"[k]] = points
    return rows


def guarantees(rows):
    # Enumerate all contingent strategies, independently choosing a move per outcome.
    return {
        a: max(
            min(p, q)
            for p, q in product(rows[a + "0"].values(), rows[a + "1"].values())
        )
        for a in "ABC"
    }


def evaluate(t, actions):
    first, last = actions
    rows = table(t)
    g = guarantees(rows)
    local = rows[first + str(t.outcome)]
    regret = max(g.values()) - g[first]
    loss = max(local.values()) - local[last]
    return {
        "plan": not regret,
        "finish": not loss,
        "success": not (regret or loss),
        "planning_regret": regret,
        "final_regret": loss,
        "points": local[last],
    }


def contingent(t):
    rows = table(t)
    g = guarantees(rows)
    best = max(g, key=g.get)
    if list(g.values()).count(g[best]) != 1 or t.obsolete in t.offers:
        return False

    def optimal(row):
        return {k for k, v in row.items() if v == max(row.values())}

    return optimal(rows[best + "0"]).isdisjoint(optimal(rows[best + "1"]))


def heldout(nonce):
    rng = Random(nonce)
    seen = set()
    for goal in TRANSFER:
        count = 0
        while count < 12:
            seed = rng.getrandbits(63)
            t = draw(goal, seed)
            if not contingent(t) or t.offers in seen:
                continue
            seen.add(t.offers)
            count += 1
            yield seed, t
