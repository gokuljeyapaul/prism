"""Reconstruct each decision after inference, without sending any answers to models."""

import argparse
from collections import Counter
from pathlib import Path

from .arena import dataset, registry
from .benchmark import MODES, read
from .model import SETTINGS, prompt


def disagreement(engine, answer):
    """Flag differences for review. An equally good alternative can be valid."""
    suggested = engine.decide()
    return {
        key: dict(engine=value, model=answer.get(key, "<missing>"))
        for key, value in suggested.items()
        if key != "reason"
        and (
            key not in answer
            or type(value) != type(answer[key])
            or answer[key] != value
        )
    }


def audit(records, specs, modes=MODES, version=2):
    expected = {}
    for row in records:
        key = tuple(
            row[k]
            for k in ("world", "variant", "seed", "skin", "difficulty", "stage", "mode")
        )
        if key in expected:
            raise ValueError(f"Duplicate response {key}")
        expected[key] = row
    tally = Counter()
    model = None
    for spec in specs:
        w = registry.start(spec)
        passed = {m: True for m in modes}
        while not w.is_terminal():
            engine = w.agent()
            matched = {}
            for mode in modes:
                row = expected.pop(
                    (
                        spec.world,
                        spec.variant,
                        spec.seed,
                        spec.skin,
                        spec.difficulty,
                        w.index + 1,
                        mode,
                    ),
                    None,
                )
                label = f"{spec} stage {w.index + 1} {mode}"
                if row is None:
                    raise ValueError("Missing response for " + label)
                model = model or row["model"]
                checks = dict(
                    world=spec.world,
                    variant=spec.variant,
                    scenario_seed=spec.seed,
                    seed=spec.seed,
                    skin=spec.skin,
                    difficulty=spec.difficulty,
                    split=spec.split,
                    trial=1,
                    stage=w.index + 1,
                    model=model,
                    mode=mode,
                    calls=1,
                    temperature=SETTINGS["temperature"],
                    model_seed=SETTINGS["seed"],
                    max_tokens=SETTINGS["max_tokens"],
                    prompt=prompt(engine, mode, version),
                    **w.verdict(w.index, row["answer"]),
                )
                if version > 1:
                    checks["prompt_version"] = version
                for key, value in checks.items():
                    if key not in row or row[key] != value:
                        raise ValueError(f"{label}: mismatched {key}")
                usage = row["usage"]
                if (
                    usage["prompt_tokens"] + usage["completion_tokens"]
                    != usage["total_tokens"]
                    or not 0 < usage["completion_tokens"] <= row["max_tokens"]
                ):
                    raise ValueError("Invalid token accounting for " + label)
                tally["calls"] += 1
                tally[mode + "_passed"] += row["passed"]
                tally[mode + "_empty"] += not row["answer"]
                passed[mode] &= row["passed"]
                matched[mode] = row["passed"]
                if mode == "prism":
                    drift = disagreement(engine, row["answer"])
                    tally["different_from_engine"] += bool(drift)
                    tally["different_but_valid"] += bool(drift and row["passed"])
                    for key in drift:
                        tally["changed_" + key] += 1
            if "direct" in matched and "prism" in matched:
                tally[
                    "both_pass"
                    if matched["direct"] and matched["prism"]
                    else "direct_only"
                    if matched["direct"]
                    else "prism_only"
                    if matched["prism"]
                    else "both_fail"
                ] += 1
            tally["stages"] += 1
            w.step({})
        tally["episodes"] += 1
        for mode, ok in passed.items():
            tally[mode + "_complete_episodes"] += ok
    if expected:
        raise ValueError("Unexpected extra response")
    return dict(tally)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    print(audit(read(args.path), dataset()))
