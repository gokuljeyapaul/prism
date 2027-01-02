"""Replay PRISM Challenges v2 without a model. Optional input-token audit with pinned vocabularies."""

import argparse
import functools
import hashlib
import json
import operator
import re
from collections import Counter
from itertools import product
from pathlib import Path

from .branch_report import comparison
from .branch_run import MODELS
from .v2_judge import grade, sample
from .v2_policy import FORMAT, SLOT
from .v2_run import FROZEN_DOMAINS, episode, receipt, tokens
from .v2_world import MOVES, STARTS, rank, verify

FREEZE = "c7fe76255362527a41fec983ca5be35911b86175"
NONCE = int(FREEZE[:15], 16)
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "branch-v2"
FILES = {"1.5B": "small.jsonl", "7B": "large.jsonl"}
METRICS = ("start", "realized", "success")
PAIRS = (
    ("direct_wide", "adaptive_wide_verified"),
    ("direct_short", "direct_wide"),
    ("sham_short", "sham_wide"),
    ("adaptive_short", "adaptive_wide"),
    ("direct_short", "sham_short"),
    ("direct_wide", "sham_wide"),
    ("sham_short", "adaptive_short"),
    ("sham_wide", "fixed_wide"),
    ("sham_wide", "adaptive_wide"),
    ("fixed_wide", "adaptive_wide"),
    ("sham_wide_verified", "adaptive_wide_verified"),
    ("fixed_wide_verified", "adaptive_wide_verified"),
    *(
        (name + "_wide", name + "_wide_verified")
        for name in ("direct", "sham", "fixed", "adaptive")
    ),
)


def audit(t, row, size, vocab=None):
    # Replay the exact public policy pipeline, including shared-selector reuse.
    calls = iter(row["calls"].values())

    def replay(req):
        raw = next(calls)
        if raw["request"] != req:
            raise ValueError("unexpected model input")
        if not (0 < raw["generated"] <= FORMAT[req["mode"]][1]):
            raise ValueError("completion length")
        if not re.fullmatch("[a-f0-9]{64}", raw["input_sha256"]):
            raise ValueError("missing receipt")
        if vocab is not None:
            for k, v in receipt(tokens(vocab, req)).items():
                if raw[k] != v:
                    raise ValueError("input tokens changed")
        return {
            k: raw[k] for k in ("prompt_tokens", "input_sha256", "answer", "generated")
        }

    expected = episode(t, replay, size, NONCE)
    if json.dumps(expected, sort_keys=True) != json.dumps(row, sort_keys=True):
        raise ValueError("trace mismatch")
    result = {}
    for name, arm in row["arms"].items():
        mode = name.split("_")[1]
        actual = row["calls"][arm["source"]]
        base = row["calls"]["direct_" + mode]["prompt_tokens"]
        if actual["prompt_tokens"] != base + (0 if name.startswith("direct") else SLOT):
            raise ValueError("unmatched input length")
        for role in ("pick", "chosen"):
            judged = grade(t, arm[role])
            if [judged["first"], judged["final"]] != arm[role + "_trajectory"]:
                raise ValueError("execution mismatch")
            if role == "pick" or mode == "wide":
                result[name + ("_verified" if role == "chosen" else "")] = judged
    return result


def controls(t):
    view = t.view()
    options = [[a + p + q for p, q in product(MOVES, repeat=2)] for a in STARTS]
    plans = functools.reduce(operator.iadd, options, [])
    ranks = {p: rank(verify(view, p)) for p in plans}
    grades = {p: grade(t, p) for p in plans}

    def best(candidates):
        return max(candidates, key=ranks.__getitem__)

    def expectation(pool):
        return {m: sum(grades[p][m] for p in pool) / len(pool) for m in METRICS}

    return {
        "uniform": expectation(plans),
        "random_verified": expectation([best(c) for c in product(*options)]),
        "symbolic": grades[best(plans)],
    }


def summary(rows):
    return {
        policy: {
            key: round(sum(row[policy][key] for row in rows), 6) for key in METRICS
        }
        for policy in rows[0]
    }


def vocab_for(size, root):
    from llama_cpp import Llama

    for name, sha in MODELS[size]:
        with (root / name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != sha:
                raise ValueError("weight mismatch")
    return Llama(
        model_path=str(root / MODELS[size][0][0]), vocab_only=True, verbose=False
    )


def report(folder=OUT, models=None):
    trials = list(sample(NONCE, FROZEN_DOMAINS))
    rows = [
        {
            "domain": t.domain,
            "seed": str(t.seed),
            "shock": t.shock,
            "split": "heldout",
            "difficulty": "strict contingent",
            "controls": controls(t),
        }
        for t in trials
    ]
    stats = {}
    for size, file in FILES.items():
        logs = [json.loads(line) for line in (folder / file).read_text().splitlines()]
        vocab = vocab_for(size, models) if models else None
        selected = Counter()
        for t, log, row in zip(trials, logs, rows, strict=True):
            row[size] = audit(t, log, size, vocab)
            selected[log["calls"]["select"]["answer"]] += 1
        if vocab is not None:
            vocab.close()
        results = [r[size] for r in rows]
        calls = [c for log in logs for c in log["calls"].values()]
        stats[size] = {
            "calls": len(calls),
            "tool_counts": dict(selected),
            "prompt_tokens": sum(c["prompt_tokens"] for c in calls),
            "generated": sum(c["generated"] for c in calls),
            "selector_prompt_tokens": sum(
                log["calls"]["select"]["prompt_tokens"] for log in logs
            ),
            "selector_generated": sum(
                log["calls"]["select"]["generated"] for log in logs
            ),
            "paired": [comparison(results, *pair) for pair in PAIRS],
            "raw_sha256": hashlib.sha256((folder / file).read_bytes()).hexdigest(),
        }

    def totals(group):
        return {
            key: summary([row[key] for row in group]) for key in ("controls", *FILES)
        }

    across = {}
    for name in rows[0]["7B"]:
        paired = [{k: r[k][name] for k in FILES} for r in rows]
        across[name] = comparison(paired, *FILES)
    return {
        "freeze": FREEZE,
        "nonce": str(NONCE),
        "n": len(rows),
        "totals": totals(rows),
        "domains": {
            k: totals([r for r in rows if r["domain"] == k]) for k in FROZEN_DOMAINS
        },
        "stats": stats,
        "across_sizes": across,
        "episodes": rows,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--models",
        type=Path,
        help="Also check input token digests using local GGUF vocabularies",
    )
    p.add_argument("--folder", type=Path, default=OUT)
    args = p.parse_args()
    print(json.dumps(report(args.folder, args.models), indent=2))
