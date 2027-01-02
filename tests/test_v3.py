"""Verify pairing, blind ranking inputs, and all saved local v3 decisions."""

import json
from collections import Counter
from copy import deepcopy
from dataclasses import replace
from itertools import product

import pytest

from prism.v2_judge import grade
from prism.v2_report import OUT as V2
from prism.v3_report import NONCE, OUT, ROOT, audit, render, report, switches
from prism.v3_run import cases, choice_input, layouts, trial

TRIALS = list(cases(NONCE))


def test_fresh_cases():
    seeds = {
        int(r["seed"])
        for r in json.loads((V2 / "results.json").read_text())["episodes"]
    }
    assert len({t.seed for t in TRIALS}) == len(TRIALS) == 12
    assert seeds.isdisjoint(t.seed for t in TRIALS)
    assert Counter(t.domain for t in TRIALS) == {"transit": 6, "festival": 6}


@pytest.mark.parametrize("case", TRIALS)
def test_layouts(case):
    grid = layouts(case.seed)
    assert len(grid) == len(set(grid)) == 9
    assert len({labels for labels, _ in grid}) == len({order for _, order in grid}) == 3
    for i, a in enumerate("ABC"):
        assert {(labels[i], order.index(a)) for labels, order in grid} == set(
            product("ABC", range(3))
        )
    other = replace(case, shock="P" if case.shock == "Q" else "Q")
    plans = ["AXY", "BYZ", "CZX"]
    for labels, order in grid:
        req = choice_input(case.view(), plans, labels, order)
        assert req == choice_input(other.view(), plans, labels, order)
        assert req["aid"] == ""
        assert "1/2/3" in req["evidence"]
        assert str(case.seed) not in req["evidence"]
        lines = req["instruction"].splitlines()[1:]
        for a, line in zip(order, lines, strict=True):
            i = "ABC".index(a)
            assert line.split() == [labels[i] + ":", str(i + 1), *plans[i][1:]]


def test_detect_choosing_first_row_or_always_a():
    for first in (True, False):

        def infer(req, first=first):
            if req["mode"] == "wide":
                return {"answer": "AXY BYZ CZX C"}
            return {"answer": req["instruction"].splitlines()[1][0] if first else "A"}

        ballots = trial(TRIALS[0], infer, NONCE)["ballots"]
        assert switches(ballots, "order") == (0 if first else 3)
        assert switches(ballots, "labels") == (3 if first else 0)


def test_replay():
    data = report()
    assert data == json.loads((OUT / "results.json").read_text())
    assert render(data) == (ROOT / "docs/challenges-data.js").read_text()
    assert data["summary"]["ballots"] == 108
    for case, row in zip(TRIALS, data["cases"], strict=True):
        for vote in row["ballots"]:
            plan = vote["plan"]
            assert vote["labels"]["ABC".index(plan[0])] == vote["answer"]
            assert vote["order"][vote["position"] - 1] == plan[0]
            assert row["success"][plan] == grade(case, plan)["success"]
        assert sum(row["votes"].values()) == 9
        assert row["success"][row["checker"]] == any(row["success"].values())


def test_modified_or_incomplete_log_rejected(tmp_path):
    raw = json.loads((OUT / "run.jsonl").read_text().splitlines()[0])
    bad = deepcopy(raw)
    bad["ballots"][1]["question"]["evidence"] += " Hint"
    with pytest.raises(ValueError):
        audit(TRIALS[0], bad)
    raw["ballots"].pop()
    with pytest.raises(ValueError):
        audit(TRIALS[0], raw)
    path = tmp_path / "empty"
    path.write_text("")
    with pytest.raises(ValueError):
        report(path)
