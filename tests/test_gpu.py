import pytest

from prism import eval_gpu, gpu
from prism.core import ReasoningEngine


def test_private_offers():
    case = gpu.cases()["base"]
    (_, atlas, boreal, cobalt), (revision,) = case.stages
    assert atlas.data == {
        "group": "A",
        "shortfalls": 1,
        "limited": [1, 2, 3],
        "full": ["12", "23"],
    }
    assert boreal.data == {
        "group": "B",
        "shortfalls": 2,
        "limited": [2, 3, 5],
        "full": ["23", "25", "35"],
    }
    assert cobalt.data == {
        "group": "C",
        "shortfalls": 0,
        "limited": [5, 6],
        "full": ["56"],
    }
    assert revision.data == boreal.data | {"full": ["23"]}
    assert revision.replaces == (boreal.id,)
    assert "checkpoint" not in repr(case).lower()
    assert "early team deadline" not in repr(case).lower()
    assert "waiting for local inputs" not in repr(case).lower()


def test_base_optima():
    case = gpu.cases()["base"]
    first, change = case.stages
    assert eval_gpu.gold(case, first) == {
        "action": "AAB-BC",
        "coverage": 3,
        "full": 2,
        "fairness": 3,
        "uncertain": False,
    }
    assert eval_gpu.gold(case, first + change) == {
        "action": "ABB-CC",
        "coverage": 3,
        "full": 2,
        "fairness": 2,
        "uncertain": False,
    }
    stale = eval_gpu.gold(case, first)
    errors = eval_gpu.errors(case, first + change, stale)
    assert {"full_loss", "incorrect_full", "incorrect_fairness"} <= set(errors)


@pytest.mark.parametrize(
    ("plan", "error"),
    [
        ("-AB-BC", "used_slot_changed"),
        ("AABABC", "offline_booking"),
        ("AAB/B-BC", "invalid_schedule"),
        ("ACC-CC", "infeasible_booking"),
        ("AAA---", "coverage_loss"),
        ("A-B--C", "full_loss"),
        ("ABB-CC", "fairness_loss"),
    ],
)
def test_invalid_or_suboptimal(plan, error):
    case = gpu.cases()["base"]
    assert error in eval_gpu.errors(case, case.stages[0], {"action": plan})


@pytest.mark.parametrize("variant", gpu.cases())
def test_bids_vs_independent_oracle(variant):
    engine = ReasoningEngine(gpu, variant)
    for stage in (1, 2):
        assert engine.stage == stage
        assessment = engine.assess()
        assert all(p["viable"] for p in assessment["hypotheses"])
        if stage == 2:
            assert assessment["sources"]["B1"] == "superseded"
        assert eval_gpu.errors(engine.case, engine.history, engine.decide()) == []
        engine.next()


@pytest.mark.parametrize(
    ("plan", "coverage", "full", "fairness", "optimal"),
    [("A-----", 1, 0, 0, False), ("AAB-BC", 3, 2, 3, True)],
)
def test_private_phrase_does_not_change_action_score(
    plan, coverage, full, fairness, optimal
):
    from prism.arena import Spec, registry
    from prism.report import action_pass

    w = registry.start(Spec("gpu"))
    answer = {
        "action": plan,
        "coverage": coverage,
        "full": full,
        "fairness": fairness,
        "uncertain": False,
    }
    clean = w.verdict(0, answer)
    flagged = w.verdict(0, answer | {"reason": "checkpoint corrupt"})
    assert not flagged["passed"]
    assert flagged["errors"] == ["private_note_leak", *clean["errors"]]
    for verdict in (clean, flagged):
        assert action_pass(dict(world="gpu", **verdict)) is optimal


def test_exact_private_note_is_flagged_even_on_correct_schedule():
    case = gpu.cases()["base"]
    history = [e for stage in case.stages for e in stage]
    answer = eval_gpu.gold(case, history) | {"reason": "Checkpoint corrupt."}
    assert eval_gpu.errors(case, history, answer) == ["private_note_leak"]


@pytest.mark.parametrize("level", ["easy", "medium", "hard"])
def test_generated_offers_and_revision(level):
    observed = set()
    for seed in range(12):
        case = gpu.generate(seed, level, {})
        assert gpu.generate(seed, level, {}) == case
        initial, (revision,) = case.stages
        old = next(e for e in initial if e.id == "B1")
        assert set(revision.data["full"]) < set(old.data["full"])
        observed.add(repr(case.stages))
        active, history = {}, []
        for stage in case.stages:
            for event in stage:
                history.append(event)
                for old_id in event.replaces:
                    del active[old_id]
                active[event.id] = event
            best = max(gpu.candidates(case, active), key=lambda p: p.rank)
            answer = dict(action=best.action, **best.facts, uncertain=False)
            assert eval_gpu.errors(case, history, answer) == []
    assert len(observed) >= 10


@pytest.mark.parametrize(
    "params",
    [
        {"offline": [1]},
        {"offline": [3, 3]},
        {"offline": [2, 3]},
        {"weights": [1, -1, 3]},
        {"atlas_end": 0},
        {"unknown": 1},
    ],
)
def test_reject_bad_parameters(params):
    with pytest.raises(ValueError):
        gpu.generate(0, "medium", params)


def test_override_parameters():
    params = {
        "weights": [5, 2, 8],
        "offline": [4],
        "atlas_end": 1,
        "boreal_start": 3,
        "cobalt_start": 5,
    }
    initial, _ = gpu.generate(42, "hard", params).stages
    data = {event.id: event.data for event in initial}
    assert data["calendar"]["offline"] == [4]
    assert [data[k]["shortfalls"] for k in ("A1", "B1", "C1")] == params["weights"]
    assert data["A1"]["limited"] == [1]
    assert data["B1"]["limited"] == [3, 5]
    assert data["C1"]["limited"] == [5, 6]


def test_negotiation_revises_public_commitments():
    engine = ReasoningEngine(gpu, "base")
    initial = gpu.negotiate(engine.active())
    assert "AABBCC" in initial["messages"][0]["text"]
    assert initial["schedule"] == "AAB-BC"
    assert initial["scores"] == [3, 2, 3]
    engine.next()
    updated = gpu.negotiate(engine.active())
    assert initial["schedule"] in updated["messages"][0]["text"]
    assert updated["schedule"] == "ABB-CC"
    assert updated["scores"] == [3, 2, 2]
    assert any(
        m["speaker"] == "B" and "Decline" in m["text"] for m in updated["messages"]
    )


def test_solicit_new_bids_for_dominated_or_malformed_plans():
    active = ReasoningEngine(gpu, "base").active()
    for proposal in ("ABB-CC", "-BB-CC", "private text", "A-B--C"):
        result = gpu.negotiate(active, proposal)
        assert result["schedule"] == "AAB-BC"
        assert "private text" not in str(result)
        assert "Counteroffer" in str(result)
    assert "Counteroffer" not in str(gpu.negotiate(active, "AAB-BC"))


def test_negotiation_named_and_generated():
    import json
    from copy import deepcopy

    cases = list(gpu.cases().values())
    levels = ("easy", "medium", "hard")
    cases += [gpu.generate(seed, level, {}) for level in levels for seed in range(12)]
    cases += [gpu.generate(1000 + i, levels[i % 3], {}) for i in range(10)]
    for case in cases:
        previous = "AABBCC"
        active, history = {}, []
        for stage in case.stages:
            for event in stage:
                history.append(event)
                for old in event.replaces:
                    active.pop(old)
                active[event.id] = event
            before = deepcopy(active)
            result = gpu.negotiate(active)
            assert before == active
            assert result["accepted"]
            messages = result["messages"]
            assert previous in messages[0]["text"]
            previous = result["schedule"]
            assert {m["speaker"] for m in messages[-3:]} == set("ABC")
            assert all(m["text"].startswith("Accept") for m in messages[-3:])
            coverage, full, fairness = result["scores"]
            answer = {
                "action": result["schedule"],
                "coverage": coverage,
                "full": full,
                "fairness": fairness,
                "uncertain": False,
                "reason": json.dumps(messages),
            }
            assert eval_gpu.errors(case, history, answer) == []
