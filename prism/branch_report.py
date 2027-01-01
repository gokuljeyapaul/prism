"""Verify frozen logs without weights. Compute controls and paired comparisons."""

import json
from math import comb
from pathlib import Path

from .branch import value
from .branch_controls import symbolic_action
from .branch_registry import DEFAULT, tracks
from .branch_run import CONFIG, SYSTEM, run_pair

FREEZE = "4d95f8388546b3d0443223fbf06e42ce5d124b67"
NONCE = int(FREEZE[:15], 16)
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "branch"
METRICS = ("plan", "finish", "success")
POLICIES = ("uniform", "greedy", "planner", "small", "small+", "large", "large+")
PAIRS = (
    ("small", "small+"),
    ("large", "large+"),
    ("small", "large"),
    ("small+", "large+"),
    ("greedy", "large+"),
    ("planner", "large+"),
)


def audit(path, model, *, track=DEFAULT):
    logs = [json.loads(line) for line in path.read_text().splitlines()]
    for (seed, t), row in zip(tracks[track].generate(NONCE), logs, strict=True):
        answers = iter(
            row[arm]["turns"][i]["answer"]
            for i in range(2)
            for arm in ("direct", "prism")
        )
        expected = run_pair(t, lambda *_, it=answers: next(it), track=track)
        if track != DEFAULT:
            expected["track"] = track
        expected.update(
            nonce=NONCE,
            seed=seed,
            goal=t.goal,
            model=model,
            settings=CONFIG,
            system=SYSTEM,
        )
        if json.dumps(expected, sort_keys=True) != json.dumps(row, sort_keys=True):
            raise ValueError(f"Trace mismatch: {seed} ({model})")
    return logs


def controls(t, *, track=DEFAULT):
    spec = tracks[track]
    options = []
    for start in spec.world(t).menu():
        w = spec.world(t)
        w.step(start)
        for move in w.menu():
            options.append(spec.score(t, start + move))
    # Equal branching factor across all starts in each task.
    out = {
        "uniform": {k: sum(row[k] for row in options) / len(options) for k in METRICS}
    }
    for arm in ("greedy", "planner"):
        world = spec.world(t)
        while world.menu():
            world.step(symbolic_action(world.agent(), arm == "planner"))
        score = spec.score(t, world.actions)
        if score["points"] != value(t.goal, world.state):
            raise ValueError("Simulator disagrees with judge")
        out[arm] = {"actions": world.actions, **score}
    return out


def summary(rows):
    return {
        arm: {k: round(sum(r[arm][k] for r in rows), 3) for k in METRICS}
        for arm in POLICIES
    }


def comparison(rows, left, right):
    a, b, c, d = [
        sum(2 * int(r[left]["success"]) + int(r[right]["success"]) == k for r in rows)
        for k in (3, 2, 1, 0)
    ]
    n = b + c
    p = min(1, 2 * sum(comb(n, i) for i in range(min(b, c) + 1)) / (2**n))
    return {
        "left": left,
        "right": right,
        "both": a,
        "left_only": b,
        "right_only": c,
        "neither": d,
        "delta_pp": round(100 * (c - b) / len(rows), 2),
        "paired_p": round(p, 6),
    }


def report(folder=OUT, *, track=DEFAULT):
    small = audit(folder / "small.jsonl", "1.5B", track=track)
    large = audit(folder / "large.jsonl", "7B", track=track)
    rows = []
    for (seed, t), s, l in zip(
        tracks[track].generate(NONCE), small, large, strict=True
    ):
        # heldout() selects contingent transfer cases without difficulty tiers.
        row = {
            "seed": str(seed),
            "goal": t.goal,
            "split": "transfer",
            "difficulty": "contingent",
            **controls(t, track=track),
        }
        for name, log in (("small", s), ("large", l)):
            for suffix, mode in (("", "direct"), ("+", "prism")):
                score = log[mode].copy()
                turns = score.pop("turns")
                score["actions"] = "".join(turn["answer"] for turn in turns)
                row[name + suffix] = score
        rows.append(row)
    return {
        **(
            {"freeze": FREEZE} if track == DEFAULT else {"track": track, "nonce": NONCE}
        ),
        "n": len(rows),
        "totals": summary(rows),
        "groups": {
            g: summary([r for r in rows if r["goal"] == g])
            for g in sorted({r["goal"] for r in rows})
        },
        "paired": [comparison(rows, *pair) for pair in PAIRS],
        "episodes": rows,
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
