"""Exercise a second registration from command-line selection through site export."""

import json
import sys

import pytest

from prism import branch_run
from prism.branch import BranchWorld
from prism.branch_judge import evaluate, heldout
from prism.branch_registry import Track, register, tracks
from prism.branch_report import NONCE, audit, report
from prism.branch_site import render


@pytest.fixture
def sample_track():
    class ReverseWorld(BranchWorld):
        def menu(self):
            return super().menu()[::-1]

    def generate(nonce):
        assert nonce == NONCE
        yield next(heldout(nonce))

    def score(trial, actions):
        return {**evaluate(trial, actions), "sample": True}

    spec = Track(ReverseWorld, generate, score, lambda _: {"sample": 123})
    register("sample", spec)
    yield spec
    del tracks["sample"]


def test_selected_track(monkeypatch, tmp_path, sample_track):
    with pytest.raises(ValueError, match="duplicate"):
        register("sample", sample_track)

    monkeypatch.setattr(branch_run, "local", lambda *_: lambda text, legal: legal[0])
    for size, file in (("1.5B", "small.jsonl"), ("7B", "large.jsonl")):
        path = tmp_path / file
        monkeypatch.setattr(
            sys, "argv", ["run", size, str(NONCE), str(path), "--track", "sample"]
        )
        branch_run.main()
        log = json.loads(path.read_text())
        assert log["track"] == "sample"
        for arm in ("direct", "prism"):
            assert log[arm]["turns"][0]["answer"] == "C"
            assert log[arm]["sample"]
        with pytest.raises(ValueError, match="Trace mismatch"):
            audit(path, size)

    results = report(tmp_path, track="sample")
    assert results["n"] == 1 and "freeze" not in results
    assert results["episodes"][0]["planner"]["sample"]
    data = json.loads(
        render(results).removeprefix("window.PRISM_BRANCH = ").rstrip(";\n")
    )
    (game,) = data["games"]
    assert list(game["paths"]) == list("CBA")
    assert game["guarantees"] == {"sample": 123}
    assert game["paths"]["C"]["moves"]["X"]["sample"]
