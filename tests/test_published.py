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
