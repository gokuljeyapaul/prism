import json
from types import SimpleNamespace

import pytest

from prism.arena import Registry, Spec, registry
from prism.benchmark import MODES, aggregate, read, run, save
from prism.core import Candidate, Case, Event
from prism.model import Provider


def test_missing_configuration(monkeypatch):
    for key in ["PRISM_GGUF", "PRISM_API_KEY"]:
        monkeypatch.delenv(key, raising=False)
    with pytest.raises(RuntimeError):
        Provider().run(registry.start(Spec("press")).agent(), "direct")


def test_matched_trials(tmp_path):
    class Spy:
        def run(self, e, mode):
            assert not e.case.stages
            assert not hasattr(e.adapter, "gold")
            return dict(mode=mode, answer={}, model="test", seconds=0)

    rows = list(run([Spec("cameras")], MODES, 2, Spy()))
    assert len(rows) == 12
    inputs = [json.loads(r["prompt"]) for r in rows]
    assert all("gold" not in i for i in inputs)
    for index in range(0, 12, 3):
        direct, prompted, prism = inputs[index : index + 3]
        assert (
            direct["observations"] == prompted["observations"] == prism["observations"]
        )
        assert "tools" not in direct and "tools" in prism
    assert "flash" not in rows[0]["prompt"] and "flash" in rows[3]["prompt"]
    save(rows, tmp_path / "out")
    assert read(tmp_path / "out.jsonl") == rows
    assert all(r["passed"] == 0 for r in aggregate(rows))


def test_external_registration(monkeypatch):
    def create(seed, difficulty, parameters):
        return Case(
            "Sensor",
            "Report trend",
            {"action": "up|down"},
            [[Event("meter", dict(delta=seed + 1))]],
        )

    def candidates(case, active):
        yield Candidate(
            "up" if active["meter"].data["delta"] > 0 else "down",
            {},
            {"read": True},
            ["meter"],
            "Change from meter",
        )

    adapter = SimpleNamespace(
        cases=lambda: {"base": create(0, "easy", {})},
        generate=create,
        candidates=candidates,
    )
    judge = SimpleNamespace(
        gold=lambda c, h: dict(action="up", uncertain=False),
        errors=lambda c, h, a: [] if a["action"] == "up" else ["direction"],
    )
    from prism import app

    monkeypatch.setattr(registry, "plugins", registry.plugins.copy())
    registry.register("sensor", adapter, judge)
    presets = app.recorded_presets(read(app.TRIAL))
    monkeypatch.setattr(app, "RECORDED", presets)
    assert app.options("sensor") == ["base", "generated"]
    w = registry.start(Spec("sensor", "generated", 5))
    w.step(w.agent().decide())
    assert w.evaluate(w.trajectory)[0]["passed"]
    assert w.is_terminal()
    with pytest.raises(ValueError):
        w.step({})


def test_replay_rejects_unrecorded_alias():
    from prism.benchmark import REPORTS, replay
    from prism.model import prompt

    reg = Registry()
    reg.register("alias", *registry.plugins["press"])
    alias = reg.start(Spec("alias"))
    press = registry.start(Spec("press"))
    assert prompt(alias.agent(), "direct") == prompt(press.agent(), "direct")
    with pytest.raises(ValueError, match="No matching replay"):
        replay(alias, REPORTS / "full.jsonl")


def test_recorded_presets_require_complete_archived_case():
    from prism import app
    from prism.arena import dataset

    rows = read(app.TRIAL)
    assert set(app.recorded_presets(rows).values()) == {
        s for s in dataset() if s.variant == "generated"
    }
    subset = [r for r in rows if r["world"] == "press" and r["seed"] == 1000]
    assert list(app.recorded_presets(subset).values()) == [
        Spec("press", "generated", 1000, "easy", split="variation")
    ]
    assert not app.recorded_presets(subset[:-1])


def test_stage_gate():
    from prism.app import REFERENCE, advance, execute, reset, verdict

    state = reset("cameras", "base", 0, "medium")[0]
    with pytest.raises(Exception, match="Run this stage first"):
        verdict(state)
    state = execute(state, REFERENCE)[0]
    assert verdict(state)["reference"]["gold"]["uncertain"]
    assert not advance(state)[0][2]


def test_all_replays_are_matched_and_rescore():
    from prism.arena import dataset
    from prism.benchmark import REPORTS, replay
    from prism.model import prompt

    records = read(REPORTS / "live.jsonl")
    assert len(records) == 36
    seen = set()
    for s in dataset():
        if s.split != "original":
            continue
        w = registry.start(s)
        while not w.is_terminal():
            batch = replay(w, REPORTS / "live.jsonl")
            assert len(batch) == 3
            for rec in batch:
                key = (s.world, w.index + 1, rec["mode"])
                (original,) = [
                    r for r in records if (r["world"], r["stage"], r["mode"]) == key
                ]
                seen.add(key)
                assert original["prompt"] == prompt(w.agent(), rec["mode"], version=1)
                assert "gold" not in rec and "passed" not in rec
                assert original["answer"] == rec["answer"]
                assert original["errors"] == w.verdict(w.index, rec["answer"])["errors"]
            w.step({})
    assert len(seen) == len(records)


def test_temporal_ablation_preserves_raw_input():
    from prism.model import prompt

    w = registry.start(Spec("press"))
    w.step({})
    w.step({})
    main, ablated = [
        json.loads(prompt(w.agent(), m)) for m in ("prism", "receipt_only")
    ]
    assert main["observations"] == ablated["observations"]
    assert main["tools"]["recommendation"]["action"] == "keep"
    assert ablated["tools"]["recommendation"]["action"] == "seek_status"
