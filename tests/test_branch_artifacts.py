"""Recompute scores and check both public artifacts against the run logs."""

import json
from dataclasses import replace
from pathlib import Path

import pytest

from prism.branch import draw
from prism.branch_report import OUT, audit, report
from prism.branch_site import render, scenario


def test_replay_complete():
    data = report()
    assert data == json.loads((OUT / "results.json").read_text())
    assert render(data) == Path("docs/branch-data.js").read_text()
    assert set(data["groups"]) == {row["goal"] for row in data["episodes"]}
    for row in data["episodes"]:
        assert row["split"] == "transfer"
        assert row["difficulty"] == "contingent"
    for pair in data["paired"]:
        assert (
            sum(pair[k] for k in ("both", "left_only", "right_only", "neither"))
            == data["n"]
        )
    for name in ("large", "small"):
        for suffix in ("", "+"):
            totals = data["totals"][name + suffix]
            assert totals["success"] <= min(totals["plan"], totals["finish"])


def test_audit_rejects_modified_prompts_and_missing_cases(tmp_path):
    path = tmp_path / "bad.jsonl"
    raw = (OUT / "small.jsonl").read_text().splitlines()
    path.write_text("\n".join(raw[:-1]))
    with pytest.raises(ValueError):
        audit(path, "1.5B")
    first = json.loads(raw[0])
    first["prism"]["turns"][0]["text"] += " Extra hint"
    raw[0] = json.dumps(first)
    path.write_text("\n".join(raw))
    with pytest.raises(ValueError, match="Trace mismatch"):
        audit(path, "1.5B")


def test_scenario_labels_follow_trial():
    assert scenario(draw("mural", 1))["title"] == "Mural area"
    assert scenario(draw("tuning", 1))["title"] == "Console calibration"
    trial = draw("kits", 1)
    assert scenario(trial)["title"] == "Kits"
    assert scenario(trial)["hasLocks"] is False
    assert scenario(replace(trial, blocked="XYZ"))["hasLocks"] is True
