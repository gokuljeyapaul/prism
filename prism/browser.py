"""Stateless Pyodide bridge. Only score() touches the independent judge."""

import json
import re
from dataclasses import asdict

from .arena import Spec, registry
from .audit import disagreement
from .benchmark import MODES
from .hackorbit import CASES
from .inspector import public_view
from .model import SETTINGS, prompt, schema


def _episode(world, spec, params):
    stages = []
    seen = 0
    while not world.is_terminal():
        agent = world.agent()
        inputs = agent.visible_history()
        stages.append(
            {
                "events": inputs[seen:],
                "lab": public_view(spec.world, agent),
                "trace": agent.assess(),
            }
        )
        seen = len(inputs)
        world.step({})
    return {
        **asdict(spec),
        "spec": {**asdict(spec), "parameters": params},
        "title": world.title,
        "label": CASES.get(spec.world, {}).get(spec.variant),
        "case": agent.case.name,
        "task": agent.case.task + " " + agent.case.guidance,
        "audience": agent.case.audience,
        "purpose": agent.case.purpose,
        "stages": stages,
    }


def _matches(value, rule):
    """Supported scalar subset of the provider's response schema."""
    if "enum" in rule:
        return value in rule["enum"]
    if "pattern" in rule:
        return isinstance(value, str) and re.fullmatch(rule["pattern"], value)
    kinds = {int: "integer", str: "string", bool: "boolean", type(None): "null"}
    required = rule["type"]
    return kinds.get(type(value)) in (
        required if isinstance(required, list) else [required]
    )


def _unique(items):
    result = dict(items)
    if len(result) != len(items):
        raise ValueError("Duplicate JSON keys")
    return result


def _parse(raw, agent):
    if not isinstance(raw, str) or len(raw) > 32768:
        return {}
    try:
        answer = json.loads(raw, object_pairs_hook=_unique)
    except (ValueError, RecursionError):
        return {}
    props = schema(agent.case)["properties"]
    if not isinstance(answer, dict) or answer.keys() != props.keys():
        return {}
    if not all(_matches(answer[key], rule) for key, rule in props.items()):
        return {}
    # Don't forward any free text from an external-memory model to the DOM.
    if hasattr(agent.adapter, "sanitize"):
        return agent.adapter.sanitize(agent.case, agent.history, answer)
    return answer


def _score(world, agent, outputs):
    if not isinstance(outputs, dict) or not outputs.keys() <= set(MODES):
        raise ValueError("Unexpected response mode")
    recommendation = agent.decide()
    verdict = world.verdict(world.index, recommendation)
    gold = verdict.pop("gold")
    results = {"reference": {"answer": recommendation, **verdict}}
    for mode, raw in outputs.items():
        answer = _parse(raw, agent)
        if answer:
            grade = world.verdict(world.index, answer)
            grade.pop("gold")
        else:
            grade = {"passed": False, "errors": ["invalid_response"]}
        results[mode] = {"answer": answer, **grade}
    chosen = results.get("prism", results["reference"])["answer"]
    calculations = agent.explain(chosen)
    if "prism" not in outputs:
        calculations = [
            line.replace("Model", "Reference").replace("model", "reference")
            for line in calculations
        ]
    return {
        "results": results,
        "gold": gold,
        "recommendation": recommendation,
        "drift": disagreement(agent, chosen),
        "calculations": calculations,
        "trace": agent.assess(),
    }


def _run(request):
    options = dict(request["spec"])
    params = dict(options.pop("parameters", None) or {})
    spec = Spec(**options)
    world = registry.create(spec.world)
    if type(spec.seed) is not int or (spec.skin and spec.skin not in world.skins):
        raise ValueError("Invalid seed or domain")
    if spec.skin:
        params["skin"] = spec.skin
    world.generate(spec.seed, spec.difficulty, params, spec.variant)
    operation = request["op"]
    if operation == "generate":
        return _episode(world, spec, params)
    index = request.get("stage", 0)
    if type(index) is not int or not 0 <= index < world.length:
        raise ValueError("Invalid stage")
    for _ in range(index):
        world.step({})
    agent = world.agent()
    if operation == "prepare":
        return {
            "prompts": {mode: prompt(agent, mode) for mode in MODES},
            "settings": SETTINGS,
            "schema": schema(agent.case),
            "system": "Solve the task. Return only the requested JSON object.",
        }
    if operation == "score":
        return _score(world, agent, request.get("outputs", {}))
    raise ValueError("Invalid operation")


def dispatch(raw_json_string):
    try:
        return json.dumps(_run(json.loads(raw_json_string)), allow_nan=False)
    except (ValueError, TypeError, KeyError, IndexError, RecursionError, OverflowError):
        # Never echo malformed input or private content into browser error messages.
        return json.dumps(
            {
                "error": "Invalid request. Check scenario, parameters, stage and operation."
            }
        )
