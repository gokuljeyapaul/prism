import pytest

from prism.transfer import check, controls, solve, tools
from prism.transfer_run import DOMAINS


@pytest.mark.parametrize("domain", DOMAINS.values())
def test_transfer_mechanics(domain):
    for seed in range(1000):
        rows = domain.draw(seed)
        assert rows == domain.draw(seed)
        assert len(rows) == 6
        assert [domain.judge(r) for r in rows] == [domain.value(r) for r in rows]


def test_boundary():
    values = [
        (False, 31, 21),
        (True, 32, 22),
        (True, 33, 23),
        (True, 38, 24),
        (False, 39, 25),
        (True, 36, 26),
    ]
    assert check(values, "AE") is None
    assert check(values, "BC") == "B"
    assert check(values, "AD") == "D"
    assert controls(values).count("D") == 5
    assert "38" not in tools(values, "FC")
    assert "24" not in tools(values, "FG")
    prompts = []

    def infer(q, g):
        prompts.append(q)
        return {"text": "FC" if len(prompts) == 1 else "AB"}

    result = solve("facts", values, infer, 1701010101)
    assert len(prompts) == 5
    assert all("facts" in q and "1701010101" not in q for q in prompts)
    assert all("38" not in q for q in prompts[:2])
    assert result["arms"]["direct"]["checked"] == "B"
    assert result["arms"]["FC"]["first"] == "A"
    assert all(
        sum(k in q for k in ("Feasible (1=yes)", "Gain A-F", "Cost A-F")) == 2
        for q in prompts[2:]
    )
