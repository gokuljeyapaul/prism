"""PRISM Challenges v1 invariants, independent of model installation."""

from dataclasses import replace
from itertools import product

import pytest

from prism.branch import (
    DEV,
    FIRST,
    LAST,
    BranchWorld,
    draw,
    ledger,
    partial,
    prompt,
    value,
)
from prism.branch_controls import symbolic_action
from prism.branch_judge import contingent, evaluate, guarantees, heldout, table
from prism.branch_report import NONCE, comparison, controls
from prism.branch_run import run_pair

CASES = list(heldout(NONCE))


def test_frozen_design():
    assert len(CASES) == len({seed for seed, _ in CASES}) == 24
    assert [t.goal for _, t in CASES] == ["mural"] * 12 + ["tuning"] * 12
    assert all(contingent(t) for _, t in CASES)
    assert len({t.offers for _, t in CASES}) == 24
    assert all(t.offers != draw(DEV, 0).offers for _, t in CASES)


@pytest.mark.parametrize("trial", [t for _, t in CASES])
def test_hidden_shock_indistinguishable_and_aids_are_partial(trial):
    original = BranchWorld(trial)
    other = BranchWorld(replace(trial, outcome=1 - trial.outcome))
    a, b = original.agent(), other.agent()
    assert a.case.stages == b.case.stages == []
    assert a.history == b.history
    assert prompt(a, True) == prompt(b, True)
    assert prompt(a, True).startswith(prompt(a, False) + "\n")
    assert all(
        word not in prompt(a, True).lower()
        for word in ("judge", "oracle", "gold", "recommend", "seed", "rank")
    )
    assert "old" not in a.active()
    assert ledger(a.active())[FIRST[trial.stale]] == trial.offers[trial.stale]
    assert set(partial(a)) == {i + j for i, j in product(FIRST, "PQ")}
    assert len(prompt(a, True).splitlines()) == len(prompt(a, False).splitlines()) + 7
    # Change future exchange rates. Aid cannot depend on the optimal strategy.
    changed = replace(trial, moves=tuple(reversed(trial.moves)))
    assert partial(a) == partial(BranchWorld(changed).agent())
    original.step("A")
    other.step("A")
    assert prompt(original.agent(), False) != prompt(other.agent(), False)
    assert list(partial(original.agent()).values()) == [original.state]


@pytest.mark.parametrize("trial", [draw(DEV, 0)] + [t for _, t in CASES])
def test_every_counterfactual(trial):
    # Compare independent exhaustive scores with actual counterfactual rollouts.
    rows = table(trial)
    worst = {}
    for start in FIRST:
        maxima = []
        for shock in (0, 1):
            scores = {}
            t = replace(trial, outcome=shock)
            for move in LAST:
                w = BranchWorld(t)
                w.step(start)
                facts = ledger(w.agent().active())
                assert set(facts) & set(FIRST) == {start}
                assert set(facts) & set(LAST) == set(w.menu())
                if move not in w.menu():
                    with pytest.raises(ValueError):
                        w.step(move)
                    assert w.actions == start
                    continue
                terminal = w.step(move)
                scores[move] = value(t.goal, terminal)
                assert evaluate(t, w.actions)["points"] == scores[move]
                assert w.menu() == ""
                with pytest.raises(RuntimeError):
                    w.step(move)
                with pytest.raises(RuntimeError):
                    w.agent()
            assert scores == rows[start + str(shock)]
            maxima.append(max(scores.values()))
        worst[start] = min(maxima)
    assert guarantees(rows) == worst
    assert controls(trial)["planner"]["success"]


def test_generic_agents_and_real_branching():
    t = CASES[-1][1]
    views = []
    for key in FIRST:
        w = BranchWorld(t)
        w.step(key)
        views.append((w.state, w.menu(), prompt(w.agent(), False)))
    assert all(len(set(column)) == 3 for column in zip(*views, strict=True))
    answers = iter("AB")

    def fake(_text, legal):
        return next(answers) if legal == FIRST else legal[0]

    logs = run_pair(t, fake)
    assert logs["direct"]["turns"][1]["legal"] != logs["prism"]["turns"][1]["legal"]
    for goal in (DEV, "mural", "tuning"):
        for seed in range(10):
            game = BranchWorld(draw(goal, seed))
            for mode in (True, False):
                assert symbolic_action(game.agent(), mode) in game.menu()
    for illegal in ("", "AB", None, 1, "Z"):
        with pytest.raises(ValueError):
            BranchWorld(t).step(illegal)


def test_pairs():
    rows = [
        {"a": {"success": a}, "b": {"success": b}}
        for a, b in [(1, 1), (0, 1), (0, 1), (0, 0)]
    ]
    assert comparison(rows, "a", "b") == {
        "left": "a",
        "right": "b",
        "both": 1,
        "left_only": 0,
        "right_only": 2,
        "neither": 1,
        "delta_pp": 50,
        "paired_p": 0.5,
    }
