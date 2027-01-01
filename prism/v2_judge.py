"""Exhaustive scorer. Operates on raw fixture tuples, separate from PRISM tools."""

from random import Random

from .v2_world import DOMAINS, Episode, World


def matrix(t):
    judge = DOMAINS[t.domain].judge
    return {
        a: {
            s: {
                m: judge(start, shock, move)
                for m, move in zip("XYZ", t.moves, strict=True)
            }
            for s, shock in zip("PQ", t.shocks, strict=True)
        }
        for a, start in zip("ABC", t.starts, strict=True)
    }


def maxima(rows):
    return {
        a: min(max(r.values()) for r in shocks.values()) for a, shocks in rows.items()
    }


def qualify(t):
    d = DOMAINS[t.domain]
    if len({d.after(a, b) for a in t.starts for b in t.shocks}) != 6:
        return False
    rows = matrix(t)
    g = maxima(rows)
    best = max(g, key=g.get)
    if list(g.values()).count(g[best]) != 1:
        return False
    p, q = rows[best].values()
    return (
        all(list(r.values()).count(max(r.values())) == 1 for r in (p, q))
        and max(min(p[m], q[m]) for m in "XYZ") < g[best]
    )


def sample(nonce, domains, per_domain=12):
    rng = Random(nonce)
    seen = set()
    for key in domains:
        # Randomized balanced realization, fixed before policies run.
        outcomes = list("PQ" * (per_domain // 2))
        if not outcomes or len(outcomes) != per_domain:
            raise ValueError("positive even sample required")
        rng.shuffle(outcomes)
        for shock in outcomes:
            for _ in range(10000):
                seed = rng.randrange(2**40, 2**63)
                raw = DOMAINS[key].draw(seed)
                t = Episode(key, seed, *raw, shock)
                if seed not in seen and raw[0] not in seen and qualify(t):
                    seen.update((seed, raw[0]))
                    yield t
                    break
            else:
                raise ValueError("insufficient contingent trials")


def grade(t, plan):
    a, p, q = plan
    rows = matrix(t)
    g = maxima(rows)
    plan_ok = g[a] == max(g.values())
    optimal = {
        s: rows[a][s][m] == max(rows[a][s].values()) for s, m in (("P", p), ("Q", q))
    }
    w = World(t)
    first = w.step(a)
    final = w.step(p if first["shock"] == "P" else q)
    points = rows[a][t.shock][w.actions[-1]]
    if DOMAINS[t.domain].utility(w.state) != points:
        raise ValueError("transition mismatch")
    return {
        "plan": plan,
        "first": first,
        "final": final,
        "actions": w.actions,
        "start": plan_ok,
        "recourse": optimal,
        "realized": plan_ok and optimal[t.shock],
        "success": plan_ok and all(optimal.values()),
        "points": points,
        "regret": max(g.values()) - min(rows[a]["P"][p], rows[a]["Q"][q]),
    }
