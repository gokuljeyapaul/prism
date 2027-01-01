import pytest

from prism import eval_press, press
from prism.core import ReasoningEngine
from prism.model import prompt


def test_stale_index_and_late_report():
    engine = ReasoningEngine(press)
    request, index, authorization = engine.history
    assert request.data["ref"] == "R17" and request.data["closes"] == "09:03:00"
    assert (
        request.issued_at,
        index.issued_at,
        index.received_at,
        authorization.issued_at,
    ) == ("09:01:00", "09:00:50", "09:01:16", "09:01:18")
    assert engine.decide()["action"] == "seek_status" and engine.decide()["uncertain"]
    errors = eval_press.errors(
        engine.case, engine.history, dict(action="switch", uncertain=False)
    )
    assert {"duplicate_risk", "false_certainty", "stale_index"} <= set(errors)
    assert engine.next().decide()["action"] == "keep"
    assert engine.next().decide()["action"] == "keep"
    assert (engine.history[-1].issued_at, engine.history[-1].received_at) == (
        "09:01:12",
        "09:02:30",
    )
    assert "late_reversal" in eval_press.errors(
        engine.case, engine.history, dict(action="seek_status")
    )


def test_identical_prefix_cannot_leak_later_outcome():
    for mode in ["direct", "prompted", "prism"]:
        assert (
            len({prompt(ReasoningEngine(press, k), mode) for k in press.cases()}) == 1
        )


@pytest.mark.parametrize(
    "key,final", [("cancelled", "switch"), ("cancel-race", "keep")]
)
def test_acknowledgment_is_not_final(key, final):
    engine = ReasoningEngine(press, key)
    assert engine.next().decide()["action"] == "seek_status"
    assert engine.next().decide()["action"] == "seek_status"
    assert "premature_cancellation" in eval_press.errors(
        engine.case, engine.history, {"action": "switch"}
    )
    assert engine.next().decide()["action"] == final


def test_switch_only_while_open():
    engine = ReasoningEngine(press, "rejected").next()
    assert engine.history[-1].issued_at == "09:02:20"
    assert engine.decide()["action"] == "switch" and "navy" in engine.decide()["reason"]
    assert "missed_switch" in eval_press.errors(
        engine.case, engine.history, {"action": "abstain"}
    )
    engine.reset("late-rejection")
    closing = engine.next().next().next().decide()
    assert (
        closing["tradeoff"] and closing["uncertain"] and closing["action"] == "abstain"
    )
    assert (
        engine.next().decide()["action"] == "abstain"
        and not engine.decide()["uncertain"]
    )
    assert "after_cutoff" in eval_press.errors(
        engine.case, engine.history, {"action": "switch"}
    )


@pytest.mark.parametrize("skin", [None, "payment", "shipment", "booking"])
def test_transfer(skin):
    seen = set()
    for seed in range(30):
        difficulty = ("easy", "medium", "hard")[seed % 3]
        case = press.generate(seed, difficulty, {"skin": skin})
        assert case == press.generate(seed, difficulty, {"skin": skin})
        seen.add(repr(case.stages))
        history = []
        for stage in case.stages:
            history.extend(stage)
            answer = ReasoningEngine.snapshot(press, case, history).decide()
            assert not eval_press.errors(case, history, answer)
    assert len(seen) == 30


def test_invalid_cutoff():
    with pytest.raises(ValueError):
        press.generate(8, "easy", {"cutoff_seconds": 0})
