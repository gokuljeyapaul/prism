import pytest

from prism.arena import Spec, dataset, registry
from prism.model import prompt


def test_registry():
    samples = list(dataset())
    assert len(samples) == 65
    for s in samples:
        w = registry.start(s)
        e = w.agent()
        assert not e.case.stages
        assert e.visible_history() == w.reset(s.seed).visible_history()
        while not w.is_terminal():
            agent = w.agent()
            assert prompt(agent, "direct").split('"required_json"')[0] in prompt(
                agent, "prism"
            )
            with pytest.raises(IndexError):
                w.agent(w.index + 1)
            w.step(agent.decide())
        results = w.evaluate(w.trajectory)
        assert all(row["passed"] for row in results), (s, results, w.trajectory)


@pytest.mark.parametrize("name", registry.plugins)
def test_named(name):
    for variant in registry.create(name).variants:
        w = registry.start(Spec(name, variant))
        while not w.is_terminal():
            w.step(w.agent().decide())
        assert all(v["passed"] for v in w.evaluate(w.trajectory))
