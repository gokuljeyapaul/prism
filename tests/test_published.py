from pathlib import Path

from prism.arena import dataset, registry
from prism.audit import audit
from prism.benchmark import REPORTS, read, replay
from prism.export_demo import export
from prism.report import report


def test_published_trial_and_static_demo(tmp_path):
    rows = read(REPORTS / "full.jsonl")
    demo = tmp_path / "data.js"
    stats = export(rows, dataset(), demo)
    assert stats["episodes"] == 65 and stats["stages"] == 174 and stats["calls"] == 522
    assert demo.read_bytes() == Path("docs/data.js").read_bytes()
    assert report(rows) == (REPORTS / "RESULTS.md").read_text()
    assert all(r["finish_reason"] == "stop" for r in rows)


def test_identical_observations_replay_exact_seed():
    records = read(REPORTS / "full.jsonl")
    for s in dataset():
        if s.world == "evidence" and s.seed in (1002, 1008):
            w = registry.start(s)
            batch = replay(w, REPORTS / "full.jsonl")
            for r in batch:
                (original,) = [
                    x
                    for x in records
                    if x["world"] == s.world
                    and x["seed"] == s.seed
                    and x["stage"] == 1
                    and x["mode"] == r["mode"]
                ]
                assert r["seconds"] == original["seconds"]


def test_model_prompt_controls():
    affected = [
        s for s in dataset() if s.split == "original" and s.world in ("evidence", "gpu")
    ]
    for path, version in [("live", 1), ("legacy15", 1), ("recheck", 2), ("full", 2)]:
        rows = [
            r
            for r in read(REPORTS / f"{path}.jsonl")
            if r["world"] in ("evidence", "gpu")
            and r["mode"] == "prism"
            and r["split"] == "original"
        ]
        assert audit(rows, affected, ("prism",), version)["calls"] == 5


def test_supplement_audit_and_replay(tmp_path):
    from prism.benchmark import run, save
    from prism.hackorbit import scenarios

    rows = read(REPORTS / "supplement.jsonl")
    demo = tmp_path / "supplement.js"
    specs = scenarios()
    stats = export(rows, specs, demo, variable="SUPPLEMENT")
    assert (stats["episodes"], stats["stages"], stats["calls"]) == (11, 30, 90)
    assert demo.read_bytes() == Path("docs/supplement.js").read_bytes()
    save(rows, tmp_path / "supplement")
    for ext in ("csv", "json"):
        filename = "supplement." + ext
        assert (tmp_path / filename).read_bytes() == (REPORTS / filename).read_bytes()
    assert all(r["passed"] for r in run(specs))
    for s in specs:
        w = registry.start(s)
        while not w.is_terminal():
            batch = replay(w, REPORTS / "supplement.jsonl")
            assert all(
                r["answer"]
                == next(
                    x["answer"]
                    for x in rows
                    if x["variant"] == s.variant
                    and x["stage"] == w.index + 1
                    and x["mode"] == r["mode"]
                )
                for r in batch
            )
            w.step({})


def test_interactive_views_match_judges():
    from prism.hackorbit import scenarios
    from prism.inspector import public_view

    for spec in [*dataset(), *scenarios()]:
        if spec.world not in ("gpu", "cameras"):
            continue
        w = registry.start(spec)
        previous = "AABBCC"
        while not w.is_terminal():
            view = public_view(spec.world, w.agent())
            if spec.world == "gpu":
                assert view["accepted"] and view["initial"] == previous
                previous = view["schedule"]
                coverage, full, fairness = view["scores"]
                answer = dict(
                    action=previous,
                    coverage=coverage,
                    full=full,
                    fairness=fairness,
                    uncertain=False,
                )
            else:
                possibilities = {
                    route["north"] for route in view["worlds"] if route["viable"]
                }
                assert possibilities
                action = (
                    next(iter(possibilities)) if len(possibilities) == 1 else "abstain"
                )
                answer = dict(
                    action=action,
                    recall=action == "stripes",
                    uncertain=action == "abstain",
                )
            assert w.verdict(w.index, answer)["passed"]
            w.step({})


def test_name_only_exposure_at_withdrawal():
    from prism.hackorbit import scenarios
    from prism.inspector import public_view

    for spec in scenarios():
        if spec.world != "memory":
            continue
        w = registry.start(spec)
        w.step({})
        lab = public_view("memory", w.agent())
        for item in ("caption", "Spanish audio", "cache"):
            fields = lab[item]
            assert set(fields["name_only"]) == {"departure", "presence", "why"}
            assert fields["origins"]["departure"] == ["A", "B"]
            expected = (
                ["departure"] if spec.variant != "research-pdf" else fields["name_only"]
            )
            assert fields["provenance"] == expected


def test_local_supplement_preserves_existing_outputs(tmp_path, monkeypatch):
    import pytest

    from prism import hackorbit

    monkeypatch.setenv("PRISM_GGUF", "fixture.gguf")
    monkeypatch.setattr(hackorbit, "REPORTS", tmp_path)
    published = tmp_path / "supplement.jsonl"
    published.write_text("original")
    with pytest.raises(FileExistsError):
        hackorbit.run_trial(published, True)

    def broken(*args, **kwargs):
        raise RuntimeError("failed loading model")
        yield

    monkeypatch.setattr(hackorbit, "run", broken)
    with pytest.raises(RuntimeError, match="failed loading"):
        hackorbit.run_trial(None, True)
    assert published.read_text() == "original"
    assert list(tmp_path.iterdir()) == [published]
