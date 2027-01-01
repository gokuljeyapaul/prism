"""Published v2 data and simulator replay regression checks."""

import json
from copy import deepcopy

import pytest

from prism.v2_judge import sample
from prism.v2_report import FILES, FROZEN_DOMAINS, NONCE, OUT, ROOT, audit, report
from prism.v2_site import render


def test_frozen_replay():
    data = report()
    assert data == json.loads((OUT / "results.json").read_text())
    assert render() == (ROOT / "docs/plans-data.js").read_text()
    for size in FILES:
        stats = data["stats"][size]
        assert stats["calls"] == data["n"] * 8 - stats["tool_counts"].get("L", 0)
        assert sum(stats["tool_counts"].values()) == data["n"]
        for pair in stats["paired"]:
            assert (
                sum(pair[k] for k in ("both", "left_only", "right_only", "neither"))
                == data["n"]
            )
        for row in data["episodes"]:
            for name, score in row[size].items():
                assert score["success"] <= score["realized"] <= score["start"]
                if name.endswith("_wide"):
                    # Unique optimal start implies a passing plan can never be displaced.
                    assert score["success"] <= row[size][name + "_verified"]["success"]


def test_tamper_checks():
    t = next(sample(NONCE, FROZEN_DOMAINS))
    original = json.loads((OUT / "small.jsonl").read_text().splitlines()[0])
    for path in (
        ("calls", "adaptive_short", "request", "aid"),
        ("arms", "direct_wide", "pick"),
        ("calls", "sham_short", "prompt_tokens"),
        ("arms", "fixed_wide", "chosen_trajectory"),
        ("seed",),
    ):
        row = deepcopy(original)
        target = row
        for k in path[:-1]:
            target = target[k]
        target[path[-1]] = "corrupt"
        with pytest.raises(ValueError):
            audit(t, row, "1.5B")
