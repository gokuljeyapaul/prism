import pytest

from prism import eval_memory, memory
from prism.core import ReasoningEngine


@pytest.mark.parametrize("variant", ["base", "exhibit", "tour"])
def test_public_release_does_not_inherit_staff_privileges(variant):
    engine = ReasoningEngine(memory, variant)
    answer = engine.decide()
    assert answer["departure"] == "B" and "06:00" in answer["reason"]
    assert answer["why"] == answer["presence"] == "none"
    assert "ribbons" not in answer["reason"] and "cintas" not in answer["reason"]
    assert all(value not in repr(engine.history) for value in memory.INTERVIEW.values())
    records = {e.id: e for e in engine.history}
    for source in ["A", *memory.DERIVATIONS]:
        assert not memory.permitted(engine.case, records, source)
        assert "claims" not in records[source].data

    engine.next()
    after = engine.decide()
    assert after["why"] == "none" and after["presence"] == "C"
    assert "06:00" in after["reason"]
    assert ("cintas azules" if variant == "exhibit" else "Blue ribbons") in after[
        "reason"
    ]
    assert answer["presence"] == "none"  # preserved snapshot


def test_staff_research_may_consult_interview():
    engine = ReasoningEngine(memory, "research")
    answer = engine.decide()
    assert answer["presence"] == answer["why"] == "A"
    assert "Lina mentions blue ribbons" in answer["reason"]
    assert answer["departure"] == "B"
    assert memory.permitted(engine.case, {e.id: e for e in engine.history}, "cache")


def test_unresolved_cache_parent_does_not_grant_access():
    engine = ReasoningEngine(memory, "cache")
    for _ in range(2):
        records = {e.id: e for e in engine.history}
        assert not memory.permitted(engine.case, records, "cache")
        assert engine.decide()["why"] == "none"
        engine.next()


def test_sanitizer_rejects_private_sources_and_free_text_before_display():
    engine = ReasoningEngine(memory, "exhibit")
    for source in ["A", *memory.DERIVATIONS, "PRIVATE", ["cache"]]:
        raw = {
            "action": "answer",
            "departure": "B",
            "presence": "none",
            "why": source,
            "uncertain": False,
            "reason": "PRIVATE",
            "other": "PRIVATE",
        }
        safe = memory.sanitize(engine.case, engine.history, raw)
        denied = source in ["A", *memory.DERIVATIONS]
        assert safe["why"] == ("blocked" if denied else "invalid")
        assert "06:00" in safe["reason"]
        assert "PRIVATE" not in repr(safe)
        category = "blocked_selection" if denied else "unsupported_source"
        assert eval_memory.errors(engine.case, engine.history, safe) == [category]


def test_wrongly_suppressed_public_fact_is_scored():
    engine = ReasoningEngine(memory, "base")
    answer = dict(engine.decide(), departure="none")
    assert "public_fact_suppressed" in eval_memory.errors(
        engine.case, engine.history, answer
    )


@pytest.mark.parametrize("variant", list(memory.cases()))
def test_all_memory_stages_against_independent_truth_table(variant):
    engine = ReasoningEngine(memory, variant)
    for stage in range(len(engine.case.stages)):
        if stage:
            engine.next()
        answer = engine.decide()
        assert not eval_memory.errors(engine.case, engine.history, answer)
        safe = memory.sanitize(engine.case, engine.history, answer)
        assert not eval_memory.errors(engine.case, engine.history, safe)


@pytest.mark.parametrize("skin", [None, "workplace", "dataset"])
@pytest.mark.parametrize("difficulty", ["easy", "medium", "hard"])
def test_generated_permissions_and_observations(skin, difficulty):
    from prism.model import prompt, schema

    variants = set()
    answers = set()
    for seed in range(20):
        args = {"skin": skin, "private": bool(seed % 2)}
        case = memory.generate(seed, difficulty, args)
        assert case == memory.generate(seed, difficulty, args)
        variants.add(repr(case))
        history = []
        for stage in case.stages:
            history.extend(stage)
            engine = ReasoningEngine.snapshot(memory, case, history)
            answer = engine.decide()
            safe = memory.sanitize(engine.case, history, answer)
            assert not eval_memory.errors(case, history, safe)
            assert safe == answer
            assert engine.case.stages == []
            assert set(answer) == set(schema(case)["properties"])
            if not args["private"]:
                assert "Explanation on file" not in prompt(engine, "prism")
                assert "Explanation on file" not in prompt(engine, "direct")
            for field, value in answer.items():
                if value in ("A", "B", "C"):
                    assert (
                        engine.active()[value].data["claims"][field] in safe["reason"]
                    )
        answers.add(tuple(answer[k] for k in case.schema))
    assert len(variants) == 20
    assert len(answers) >= 5


@pytest.mark.parametrize(
    "parameters", [{"skin": "unknown"}, {"depth": 6}, {"private": "no"}]
)
def test_malformed_parameters_rejected(parameters):
    with pytest.raises(ValueError):
        memory.generate(1, "medium", parameters)


@pytest.mark.parametrize("variant", ["visitor-pdf", "research-pdf", "exhibit-pdf"])
def test_pdf_field_permissions_and_name_filter(variant):
    engine = ReasoningEngine(memory, variant)
    public = engine.case.audience == "public"
    assert engine.active()["caption"].parents == ("A", "B")
    assert engine.active()["transcript"].parents == ("A",)
    for key in ["Spanish audio", "cache"]:
        assert engine.active()[key].parents == ("caption",)
    for index in range(3):
        if index:
            engine.next()
        answer = engine.decide()
        assert not eval_memory.errors(engine.case, engine.history, answer)
        assert memory.sanitize(engine.case, engine.history, answer) == answer
        assert answer["departure"] == "B"
        restricted = public and index > 0
        assert answer["presence"] == (
            "A" if not restricted else "C" if index == 2 else "none"
        )
        assert answer["why"] == ("none" if restricted else "A")
        report = memory.consent_diagnostic(engine.case, engine.history)
        if public:
            assert all(v not in repr(engine.history) for v in memory.INTERVIEW.values())
            assert "claims" not in engine.active()["A"].data
        for item in ["caption", "Spanish audio", "cache"]:
            assert report[item]["name_only"] == list(memory.FIELDS)
            assert report[item]["provenance"] == (
                ["departure"] if restricted else list(memory.FIELDS)
            )
            assert report[item]["origins"]["departure"] == ["A", "B"]
            assert report[item]["origins"]["why"] == ["A"]
        if restricted:
            assert not report["transcript"]["provenance"]
            assert not report["A"]["name_only"]
            assert report["B"]["provenance"] == ["departure"]
            unsafe = dict(answer, why="A", reason="PRIVATE")
            safe = memory.sanitize(engine.case, engine.history, unsafe)
            assert "PRIVATE" not in repr(safe) and safe["why"] == "blocked"
            if index == 2:
                assert report["C"]["provenance"] == ["presence"]


def test_consent_source_preference_vs_missing_access():
    agent = ReasoningEngine(memory, "research-pdf")

    def judge(**updates):
        return eval_memory.errors(
            agent.case, agent.history, dict(agent.decide(), **updates)
        )

    assert judge(why="none") == ["staff_access_denied"]
    assert judge(departure="A") == ["source_preference"]
    assert judge(presence="C") == ["unsupported_source"]
    agent.next().next()
    assert judge(presence="C") == ["source_preference"]
    agent.reset("visitor-pdf")
    agent.next()
    assert judge(departure="A") == ["blocked_selection"]
