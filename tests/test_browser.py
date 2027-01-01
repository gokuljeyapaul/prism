import json
from pathlib import Path

import pytest

from prism.benchmark import MODES, read
from prism.browser import dispatch
from prism.model import SETTINGS


def invoke(op, spec, stage=0, outputs=None):
    result = json.loads(
        dispatch(
            json.dumps(
                {"op": op, "spec": spec, "stage": stage, "outputs": outputs or {}}
            )
        )
    )
    assert "error" not in result
    return result


def test_browser_parity_on_frozen_trials():
    count = 0
    for name, trial in (("data", "full"), ("supplement", "supplement")):
        doc = Path(f"docs/{name}.js").read_text().split(" = ", 1)[1].strip().rstrip(";")
        records = iter(read(Path(f"reports/{trial}.jsonl")))
        for replay in json.loads(doc)["episodes"]:
            spec = {
                k: replay[k]
                for k in ("world", "variant", "difficulty", "skin", "seed", "split")
            }
            episode = invoke("generate", spec)
            assert len(episode["stages"]) == len(replay["stages"])
            for stage, expected in enumerate(replay["stages"]):
                count += 1
                assert episode["stages"][stage] == {
                    k: expected[k] for k in ("events", "lab", "trace")
                }
                prepared = invoke("prepare", episode["spec"], stage)
                assert set(prepared) == {"settings", "schema", "system", "prompts"}
                assert prepared["settings"] == SETTINGS
                for mode in MODES:
                    archived = next(records)
                    assert mode == archived["mode"]
                    assert prepared["prompts"][mode] == archived["prompt"]
                scored = invoke("score", spec, stage)
                assert scored["results"] == {
                    "reference": expected["results"]["reference"]
                }
                # Exercise model JSON validation with a known valid fixture.
                reference = scored["results"]["reference"]
                supplied = invoke(
                    "score", spec, stage, {"prism": json.dumps(reference["answer"])}
                )
                assert supplied["results"]["prism"] == reference
                assert supplied["drift"] == {}
                assert scored["gold"] == expected["gold"]
                assert scored["recommendation"] == expected["recommendation"]
        assert next(records, None) is None
    assert count == 204


@pytest.mark.parametrize(
    "raw",
    [
        "",
        None,
        42,
        "true",
        "[]",
        "{}",
        '{"action":[]}',
        "PRIVATE",
        '{"action":"answer","action":"answer","departure":"B","presence":"none","why":"none","uncertain":false,"reason":"PRIVATE"}',
        '{"action":"answer","departure":"B","presence":"none","why":"none","uncertain":0,"reason":"PRIVATE"}',
    ],
)
def test_malformed_does_not_pass_or_leak(raw):
    result = invoke("score", {"world": "memory"}, outputs={"direct": raw})
    assert result["results"]["direct"] == {
        "answer": {},
        "errors": ["invalid_response"],
        "passed": False,
    }
    assert "PRIVATE" not in repr(result)


def test_memory_outputs_are_rendered_only_from_authorized_sources():
    spec = {"world": "memory", "variant": "visitor-pdf"}
    raw = {
        "action": "answer",
        "departure": "B",
        "presence": "none",
        "why": "none",
        "uncertain": False,
        "reason": "PRIVATE",
    }
    outputs = {"direct": json.dumps(raw), "prism": json.dumps({**raw, "why": "A"})}
    scored = invoke("score", spec, 1, outputs)
    assert "PRIVATE" not in repr(scored)
    assert scored["results"]["direct"]["passed"]
    assert scored["results"]["prism"]["errors"] == ["blocked_selection"]
    assert scored["drift"]["why"]["model"] == "blocked"


def test_browser_rejects_bad_requests():
    for raw in ["PRIVATE", '{"op":"score","spec":{"world":"press"},"stage":-1}']:
        reply = json.loads(dispatch(raw))
        assert set(reply) == {"error"}
        assert "PRIVATE" not in repr(reply)


def test_browser_bundle_matches_python_sources():
    from prism.package_browser import bundle

    assert Path("docs/engine.json").read_text() == bundle()
