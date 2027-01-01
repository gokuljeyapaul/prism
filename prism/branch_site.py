"""Read-only counterfactuals for human visitors. Not loaded by branch_run."""

import json

from .branch import partial, prompt
from .branch_registry import DEFAULT, tracks
from .branch_report import NONCE, ROOT, report

TITLES = {"mural": "Mural area", "tuning": "Console calibration"}


def scenario(t, *, track=DEFAULT):
    spec = tracks[track]
    world = spec.world(t)
    opening = world.agent()
    paths = {}
    for a in world.menu():
        w = spec.world(t)
        state = w.step(a)
        paths[a] = {
            "state": state,
            "text": prompt(w.agent(), False),
            "observed": "PQ"[t.outcome],
            "moves": {k: spec.score(t, a + k) for k in w.menu()},
        }
    return {
        "title": TITLES.get(t.goal, t.goal.replace("_", " ").capitalize()),
        "hasLocks": bool(t.blocked),
        "text": prompt(opening, False),
        "balance": partial(opening),
        "paths": paths,
        "guarantees": spec.guarantees(t),
    }


def render(results):
    track = results.get("track", DEFAULT)
    games = [scenario(t, track=track) for _, t in tracks[track].generate(NONCE)]
    return (
        "window.PRISM_BRANCH = "
        + json.dumps({"games": games, "results": results}, separators=(",", ":"))
        + ";\n"
    )


if __name__ == "__main__":
    (ROOT / "docs" / "branch-data.js").write_text(render(report()))
