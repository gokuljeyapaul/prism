"""Falsifiable checks of the actual sample, tool boundary, search and controls."""

from collections import Counter
from dataclasses import replace
from itertools import product

import pytest

from prism.v2_judge import grade, matrix, maxima, sample
from prism.v2_policy import request, run, tool
from prism.v2_report import FROZEN_DOMAINS, NONCE, controls
from prism.v2_world import DOMAINS, World, choose, verify

CASES = list(sample(NONCE, FROZEN_DOMAINS))


def test_frozen_sample():
    assert (
        len(set(CASES))
        == len({t.seed for t in CASES})
        == len({t.starts for t in CASES})
        == 24
    )
    assert {t.domain for t in CASES} == set(FROZEN_DOMAINS)
    assert set(Counter((t.domain, t.shock) for t in CASES).values()) == {6}
    assert min(t.seed for t in CASES) >= 2**40


@pytest.mark.parametrize("t", CASES)
def test_no_future_in_public_input(t):
    other = replace(t, shock="P" if t.shock == "Q" else "Q")
    a, b = t.view(), other.view()
    assert a.case.stages == b.case.stages == []
    assert a.history == b.history and "old" not in a.active()
    for key in "-LABC":
        for mode in ("short", "wide"):
            req = request(a, mode, key, True)
            assert req == request(b, mode, key, True)
            assert str(t.seed) not in str(req)
            assert not any(
                k in req["aid"].lower() for k in ("score", "recommend", "best", "judge")
            )
    # A focused tool must not include a hypothetical outcome from any other start.
    assert tool(a, "A") == tool(
        replace(t, starts=(t.starts[0], t.starts[2], t.starts[1])).view(), "A"
    )
    assert tool(a, "L") == tool(replace(t, moves=t.moves[::-1]).view(), "L")


@pytest.mark.parametrize("t", CASES)
def test_all_branches_and_strict_recourse(t):
    payoffs = matrix(t)
    values = maxima(payoffs)
    best = max(values, key=values.get)
    assert list(values.values()).count(values[best]) == 1
    pq = payoffs[best]
    for scores in pq.values():
        assert list(scores.values()).count(max(scores.values())) == 1
    assert max(min(pq["P"][k], pq["Q"][k]) for k in "XYZ") < values[best]
    success = []
    states = set()
    for a, p, q in product("ABC", "XYZ", "XYZ"):
        plan = a + p + q
        scores = verify(t.view(), plan)
        assert scores == [payoffs[a]["P"][p], payoffs[a]["Q"][q]]
        for s, m in (("P", p), ("Q", q)):
            w = World(replace(t, shock=s))
            first = w.step(a)
            states.add(tuple(first["state"]))
            w.step(m)
            assert DOMAINS[t.domain].utility(w.state) == payoffs[a][s][m]
            with pytest.raises(RuntimeError):
                w.step(m)
        if grade(t, plan)["success"]:
            success.append(plan)
    assert len(states) == 6
    assert len(success) == 1
    refs = controls(t)
    assert refs["symbolic"]["plan"] == success[0]
    assert refs["uniform"]["success"] == pytest.approx(1 / 27)
    assert refs["random_verified"]["success"] == pytest.approx(1 / 9)


def test_illegal_action_or_plan_stops():
    t = CASES[0]
    with pytest.raises(ValueError):
        World(t).step("XY")
    for bad in ("XXX", "ABZ", "AY", "ABCD"):
        with pytest.raises(ValueError):
            choose(t.view(), [bad])


@pytest.mark.parametrize("selector", "LABC")
def test_adaptive_choice_and_bounded_verifier(selector):
    calls = []

    def infer(req):
        calls.append(req)
        return {
            "answer": {"select": selector, "short": "AYY", "wide": "AYY BXZ CXX B"}[
                req["mode"]
            ]
        }

    t = CASES[0]
    row = run(t.view(), infer)
    assert len(calls) == (7 if selector == "L" else 8)
    for key, arm in row["arms"].items():
        req = row["calls"][arm["source"]]["request"]
        if key.startswith("adaptive"):
            assert req["tool"] == selector and req["aid"] == tool(t.view(), selector)
        if key.startswith(("sham", "direct")):
            assert req["aid"] == ""
        assert arm["chosen"] in arm["proposals"]
        assert arm["pick"] == ("BXZ" if key.endswith("wide") else "AYY")
        assert max(map(min, arm["scores"])) == min(verify(t.view(), arm["chosen"]))
