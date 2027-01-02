"""Paired snapshot evaluation. Inference completes before the judge is called."""

import argparse
import csv
import json
from collections import Counter, defaultdict
from dataclasses import asdict
from pathlib import Path
from time import perf_counter

from .arena import dataset, registry
from .model import PROMPT_VERSION, Provider, prompt

MODES = ("direct", "prompted", "prism")
REPORTS = Path("reports")


def run_stage(w, modes, provider):
    outputs = []
    for mode in modes:
        agent = w.agent()
        start = perf_counter()
        if mode == "reference":
            record = dict(
                mode=mode,
                answer=agent.decide(),
                model="deterministic reference",
                seconds=round(perf_counter() - start, 6),
                calls=0,
            )
        else:
            record = provider.run(agent, mode)
        outputs.append(
            dict(
                **record,
                prompt=prompt(
                    agent,
                    "prism" if mode == "reference" else mode,
                    record.get("prompt_version", PROMPT_VERSION),
                ),
            )
        )
    return outputs


def score(spec, w, record, trial=1):
    i = w.index
    answer = record["answer"]
    return dict(
        **asdict(spec),
        scenario_seed=spec.seed,
        trial=trial,
        stage=i + 1,
        **{k: v for k, v in record.items() if k != "seed"},
        model_seed=record.get("seed"),
        **w.verdict(i, answer),
    )


def run(specs, modes=("reference",), trials=1, provider=None):
    provider = provider or Provider()
    specs = tuple(specs)
    for trial in range(1, trials + 1):
        for s in specs:
            w = registry.start(s)
            while not w.is_terminal():
                batch = run_stage(w, modes, provider)
                for record in batch:
                    yield score(s, w, record, trial)
                w.step({r["mode"]: r["answer"] for r in batch})


def read(path):
    return (
        [json.loads(line) for line in path.read_text().splitlines()]
        if path.exists()
        else []
    )


def replay(w, path):
    variant, difficulty, parameters = w.settings
    # Distinct seeded cases can have the same visible prefix but different
    # runtimes. Match trial identity before checking the serialized prompt.
    records = [
        r
        for r in read(path)
        if r["world"] == w.name
        and r["variant"] == variant
        and r["stage"] == w.index + 1
        and (
            variant != "generated"
            or (
                r["seed"] == w.seed
                and r["skin"] == parameters.get("skin")
                and r["difficulty"] == difficulty
            )
        )
    ]
    versions = {r.get("prompt_version", 1) for r in records}
    if len(versions) > 1:
        raise ValueError("Replay requires a single prompt version")
    version = next(iter(versions), 1)
    by_prompt = {(r["mode"], r["prompt"]): r for r in records}
    batch = []
    for mode in MODES:
        r = by_prompt.get((mode, prompt(w.agent(), mode, version)))
        if not r:
            raise ValueError(
                "No matching replay. Choose a recorded case for this model or use the deterministic reference."
            )
        batch.append({k: r[k] for k in ("mode", "model", "answer", "seconds", "usage")})
    return batch


def aggregate(rows, dimensions=("world", "mode")):
    groups = defaultdict(list)
    for r in rows:
        groups[tuple(r[k] for k in dimensions)].append(r)
    for group, batch in sorted(groups.items()):
        errors = Counter(e for r in batch for e in sorted(set(r["errors"])))
        required = [r for r in batch if r["gold"]["action"] == "abstain"]
        unknown = [r for r in batch if r["gold"]["uncertain"]]
        yield dict(
            zip(dimensions, group),
            stages=len(batch),
            passed=sum(r["passed"] for r in batch),
            uncertain_expected=len(unknown),
            false_certainty=sum(r["answer"].get("uncertain") is False for r in unknown),
            abstain_expected=len(required),
            proper_abstain=sum(
                r["answer"].get("action") == "abstain" for r in required
            ),
            errors=dict(errors),
            seconds=round(sum(r["seconds"] for r in batch), 3),
        )


def save(rows, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.with_suffix(".jsonl").open("w") as out:
        for row in rows:
            print(json.dumps(row, ensure_ascii=False), file=out, flush=True)
    rows = read(path.with_suffix(".jsonl"))
    summary = {
        d: list(aggregate(rows, (d, "mode"))) for d in ("world", "split", "difficulty")
    }
    path.with_suffix(".json").write_text(json.dumps(summary, indent=2) + "\n")
    with path.with_suffix(".csv").open("w", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {
                    k: json.dumps(v) if isinstance(v, (dict, list)) else v
                    for k, v in row.items()
                }
            )
    return summary["world"]


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--live", action="store_true")
    p.add_argument(
        "--ablate",
        action="store_true",
        help="Also evaluate receipt time in place of event time when available",
    )
    p.add_argument("--original", action="store_true")
    p.add_argument(
        "--world",
        choices=list(registry.plugins),
        action="append",
        help="Filter by registered world. Repeat for multiple worlds.",
    )
    p.add_argument(
        "--recheck",
        type=int,
        choices=[1, 2],
        help="PRISM only, original stages in selected worlds, using prompt version 1 or 2",
    )
    p.add_argument("--trials", type=int, default=1)
    p.add_argument("--out", default="reports/run")
    args = p.parse_args()
    if args.recheck:
        if not args.live or args.ablate or args.original:
            p.error("--recheck requires --live and is a standalone diagnostic")
    modes = (
        MODES + (("receipt_only",) if args.ablate else ())
        if args.live
        else ("reference",)
    )
    if args.live and not Provider().ready:
        p.error(
            "Live inference requires PRISM_GGUF or PRISM_URL, PRISM_MODEL and PRISM_API_KEY"
        )
    if args.trials < 1:
        p.error("At least one trial required")
    specs = [s for s in dataset() if not args.original or s.split == "original"]
    if args.world:
        specs = [s for s in specs if s.world in args.world]
    if args.recheck:
        modes = ("prism",)
        specs = [s for s in specs if s.split == "original"]
    provider = Provider(args.recheck or PROMPT_VERSION)
    for row in save(run(specs, modes, args.trials, provider), args.out):
        print(row)
