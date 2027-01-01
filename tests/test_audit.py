import json
import pytest
from prism.arena import Spec, dataset, registry
from prism.audit import audit, disagreement
from prism.benchmark import REPORTS, read
from prism.model import prompt


def test_original_model_investigation():
    original = [s for s in dataset() if s.split == "original"]
    rows = read(REPORTS / "live.jsonl")
    counts = audit(rows, original, version=1)
    assert counts["different_from_engine"] == 4
    assert counts["changed_east_intensity"] == 3
    assert counts["changed_company_total"] == 2
    assert counts["changed_fairness"] == 1
    assert counts["different_but_valid"] == 0
    recheck = read(REPORTS / "recheck.jsonl")
    affected = [s for s in original if s.world in ("evidence", "gpu")]
    assert audit(recheck, affected, ("prism",))["calls"] == 5
    for broken in [
        rows[:-1],
        rows + rows[:1],
        [dict(rows[0], prompt="changed"), *rows[1:]],
        [dict(rows[0], passed=not rows[0]["passed"]), *rows[1:]],
    ]:
        with pytest.raises(ValueError):
            audit(broken, original, version=1)


def test_action_score_disagreement_without_rewriting():
    agent = registry.start(Spec("gpu")).agent()
    wrong = dict(action="ABB-CC", coverage=3, full=2, fairness=1, uncertain=False)
    assert disagreement(agent, wrong) == dict(
        action=dict(engine="AAB-BC", model="ABB-CC"), fairness=dict(engine=3, model=1)
    )
    assert wrong["action"] == "ABB-CC"
    assert "company_total" in disagreement(registry.start(Spec("evidence")).agent(), {})


def test_recommendation_keeps_fields_aligned():
    for s in dataset():
        w = registry.start(s)
        while not w.is_terminal():
            e = w.agent()
            data = json.loads(prompt(e, "prism"))
            result = data.pop("tools")
            assert data == json.loads(prompt(e, "direct"))
            assert list(result["recommendation"]) == list(data["required_json"])
            assert result["recommendation"] == e.decide()
            assert "hypotheses" not in result
            w.step({})
