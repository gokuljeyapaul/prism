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


def test_paired():
    from prism.transfer_report import compare

    pairs = [
        {"adaptive_checked": a, "other": b} for a, b in [(1, 0)] * 6 + [(1, 1), (0, 0)]
    ]
    assert compare(pairs, "other") == {
        "both": 1,
        "adaptive_only": 6,
        "other_only": 0,
        "neither": 1,
        "p": 0.03125,
    }
    assert compare(pairs[-2:], "other")["p"] == 1


def test_malformed():
    result = solve("facts", [(True, 1, 0)] * 6, lambda q, g: {"text": "AA"}, 1)
    assert all(
        a["first"] is None and a["checked"] is None for a in result["arms"].values()
    )


def test_replay_cohort(tmp_path):
    import json

    from prism.transfer_report import OUT, report

    data = report()
    assert data == json.loads((OUT / "results.json").read_text())
    rows = [json.loads(r) for r in (OUT / "run.jsonl").read_text().splitlines()]
    assert len(rows) == len({r["seed"] for r in rows}) == 18
    assert [v["n"] for v in data["domains"].values()] == [6] * 3
    for r, c in zip(rows, data["cases"], strict=True):
        values = r["values"]

        def winner(opts, values=values):
            legal = [a for a in opts if values[ord(a) - 65][0]]
            return max(
                legal,
                key=lambda a: values[ord(a) - 65][1] - values[ord(a) - 65][2],
                default=None,
            )

        assert winner("ABCDEF") == r["gold"]
        for k, v in r["arms"].items():
            assert v["checked"] == winner(v["call"]["text"])
            assert str(r["seed"]) not in v["call"]["question"]
            assert c["pass"][k + "_checked"] == (v["checked"] == r["gold"])
        assert c["pass"]["adaptive_checked"] == c["pass"][c["route"] + "_checked"]
    assert data["summary"]["uniform_checked_wins"] == 90
    path = tmp_path / "bad.jsonl"
    rows[0]["selector"]["question"] += " hint"
    path.write_text("\n".join(map(json.dumps, rows)))
    with pytest.raises(ValueError):
        report(path)
    path.write_text("")
    with pytest.raises(ValueError):
        report(path)
