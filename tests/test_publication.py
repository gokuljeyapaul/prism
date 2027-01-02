"""Check publication inputs and the exact static output, with no network."""

import json
import re
from collections import Counter

from prism.publication import CREDIT, DOC, REPO, ROOT, build, outcomes
from prism.report import action_pass


def test_published_sources():
    html = build()
    assert html == (DOC / "index.html").read_text()
    paper = (ROOT / "PRISM_RESEARCH_REPORT.md").read_text()
    assert CREDIT in html and CREDIT in paper
    for f in [ROOT / "PRISM_RESEARCH_REPORT.md", *DOC.glob("*.md")]:
        for dest in re.findall(r"\]\(([^)]+)\)", f.read_text()):
            if not dest.startswith("https://"):
                assert (f.parent / dest.split("#")[0]).resolve().exists(), (f, dest)
    for dest in re.findall('href="([^"]+)"', html):
        if dest.startswith(REPO):
            assert (ROOT / dest[len(REPO) :]).is_file(), dest
        elif dest.startswith("#"):
            assert 'id="' + dest[1:] + '"' in html
        else:
            assert dest.startswith(("../", "https://", "publication.css")), dest
    assert not re.search(r"@[A-Z]+@", html)


def test_bibliography():
    refs = (DOC / "REFERENCES.md").read_text()
    entries = re.findall(
        r"^\*\*\[(\d+)\]\*\*.*?\]\((https://[^)]+)\)", refs, re.MULTILINE
    )
    assert len(entries) == len({url for _, url in entries}) >= 31
    ids = [i for i, _ in entries]
    assert list(map(int, ids)) == list(range(1, len(entries) + 1))
    assert ids == re.findall('id="ref-([0-9]+)"', build())
    for name in ["RESEARCH_MATRIX", "FOUNDATIONS", "../../PRISM_RESEARCH_REPORT"]:
        assert set(re.findall(r"\[(\d+)\]", (DOC / (name + ".md")).read_text())) <= set(
            ids
        )


def test_original_comparisons():
    def rows(name):
        return [
            json.loads(line)
            for line in (ROOT / f"reports/{name}.jsonl").read_text().splitlines()
        ]

    rows_all = rows("full") + rows("reference")
    modes = ["direct", "prompted", "prism", "reference"]
    assert Counter(r["mode"] for r in rows_all) == {m: 174 for m in modes}
    first, *others = outcomes()
    assert len(others) == 4
    assert first[5] == 174
    assert (
        [v for _, v in first[6]]
        == [sum(r["passed"] for r in rows_all if r["mode"] == m) for m in modes]
        == [1, 0, 169, 174]
    )
    assert [sum(action_pass(r) for r in rows_all if r["mode"] == m) for m in modes] == [
        96,
        86,
        172,
        174,
    ]
    assert [row[5] for row in others] == [24, 24, 12, 18]


def test_registry_example():
    (code,) = re.findall(
        r"```python\n(.*?)```", (DOC / "FRAMEWORK.md").read_text(), re.DOTALL
    )
    exec(compile(code, "FRAMEWORK.md", "exec"), {})  # noqa: S102 - tracked Python example, tested like other repository code


def test_observed_dependencies():
    """Keep exploratory diagnostics reproducible without changing the generators."""

    def records(file):
        return [
            json.loads(line)
            for line in (ROOT / "reports" / file).read_text().splitlines()
        ]

    full = records("full.jsonl")
    for mode, blocked in [("direct", 12), ("prompted", 12), ("prism", 0)]:
        main = {r["prompt"] for r in full if r["mode"] == mode}
        supplement = [
            r["prompt"] for r in records("supplement.jsonl") if r["mode"] == mode
        ]
        assert len(set(supplement)) == 25
        assert len(set(supplement) - main) == 24
        assert sum(p in main for p in supplement) == 4
        errors = Counter(
            e
            for r in full
            if r["mode"] == mode and r["world"] == "memory"
            for e in r["errors"]
        )
        assert errors["blocked_selection"] == blocked
        if mode == "prism":
            assert errors == {"unsupported_source": 3}

    cameras = Counter()
    for r in full:
        if r["mode"] != "direct" or r["world"] != "cameras":
            continue
        observations = json.loads(r["prompt"])["observations"]
        guess = next(
            o["data"]["guess"].split()[0]
            for o in observations
            if o["id"] == "volunteer"
        )
        answer = r["gold"]["action"]
        if answer != "abstain":
            assert {answer, guess} == {"circle", "stripes"}
        cameras[answer == "abstain"] += 1
    assert cameras == {False: 15, True: 7}
    pilot = records("transfer/run.jsonl")

    def frequency(arm):
        return sum("F" in r["arms"][arm]["call"]["text"] for r in pilot)

    assert [frequency(arm) for arm in ("direct", "FG", "FC", "GC")] == [14, 18, 18, 18]


def test_retrospective_controls():
    """Exploratory comparisons suggested during review, outside frozen protocols."""
    from prism.transfer import LABELS, PAIRS, check
    from prism.transfer_report import results

    main = [
        json.loads(line)
        for line in (ROOT / "reports/full.jsonl").read_text().splitlines()
    ]
    answers = [
        r["gold"]["action"]
        for r in main
        if r["world"] == "memory" and r["mode"] == "direct"
    ]
    assert answers == ["answer"] * 35
    press = [r["gold"] for r in main if r["world"] == "press" and r["mode"] == "direct"]
    assert len(press) == 62
    assert (
        press.count({"action": "seek_status", "uncertain": True, "tradeoff": False})
        == 41
    )
    assert sum(r["action"] == "seek_status" for r in press) == 41

    totals = Counter()
    for line in (ROOT / "reports/transfer/run.jsonl").read_text().splitlines():
        row = json.loads(line)
        values = row["values"]
        scores = results(row)
        wins = sum(scores[k + "_checked"] for k in PAIRS)
        totals[wins] += 1
        if 0 < wins < 3:
            totals["adaptive"] += scores["adaptive_checked"]
        feasible = [i for i, (ok, g, c) in enumerate(values) if ok]
        # Stable sorting preserves A–F order on ties.
        for method, ordered in [
            ("FG", sorted(feasible, key=lambda i, v=values: -v[i][1])),
            (
                "GC",
                sorted(range(len(values)), key=lambda i, v=values: v[i][2] - v[i][1]),
            ),
        ]:
            pair = "".join(LABELS[i] for i in ordered[:2])
            totals[method] += pair[0] == row["gold"]
            totals[method + " checked"] += check(values, pair) == row["gold"]
    assert totals == {
        0: 9,
        1: 4,
        3: 5,
        "adaptive": 2,
        "FG": 17,
        "GC": 17,
        "FG checked": 18,
        "GC checked": 18,
    }


def test_hindsight_opportunity():
    from prism.transfer import PAIRS
    from prism.transfer_report import compare

    rows = json.loads((ROOT / "reports/transfer/results.json").read_text())["cases"]
    for row in rows:
        scores = row["pass"]
        if row["domain"] == "one":
            assert all(
                scores[pair + "_checked"] == scores["direct_checked"] for pair in PAIRS
            )
    perfect_route = [
        {**r["pass"], "adaptive_checked": r["pass"]["hindsight"]} for r in rows
    ]
    for k in ["direct_checked", "FG_checked"]:
        result = compare(perfect_route, k)
        assert (result["adaptive_only"], result["other_only"], result["p"]) == (
            3,
            0,
            0.25,
        )
