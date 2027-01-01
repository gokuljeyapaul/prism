from prism import cameras, evidence
from prism.core import Event, ReasoningEngine, roots


def test_mills():
    e = ReasoningEngine(evidence)
    a = e.decide()
    assert (a["east_intensity"], a["east_total"], a["origins"], a["company_total"]) == (
        -40,
        20,
        1,
        None,
    )
    assert e.next().decide()["company_total"] == -20
    assert e.next().decide()["company_total"] == -5
    assert e.decide()["company_intensity"] is None
    assert e.assess()["sources"]["west"] == "superseded"
    e.reset("delayed")
    assert e.next().next().decide()["company_total"] == -5


def test_camera():
    e = ReasoningEngine(cameras)
    assert e.decide()["uncertain"]
    assert [
        c.action for c in cameras.worlds(e.case, e.active()) if all(c.checks.values())
    ] == ["circle", "stripes", "circle", "circle"]
    assert e.next().decide()["action"] == "circle"
    for key in ["six", "narrowed"]:
        e.reset(key)
        assert e.decide()["recall"] is False and not e.decide()["uncertain"]
    e.reset("five")
    assert e.decide()["action"] == "abstain"


def test_cycle():
    assert not roots({"a": Event("a", {}, parents=("a",))}, "a")


def test_rounding():
    assert evidence.pct([20000, 24900]) == 24
    assert evidence.pct([20000, 21900]) == 10


def test_minute_boundary():
    assert cameras.clock("16:03:02") - cameras.clock("16:02:55") == 7
