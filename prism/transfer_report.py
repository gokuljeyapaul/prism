"""Replay the frozen transfer cohort without inference."""

import argparse
import hashlib
import json
import re
from collections import Counter
from math import comb
from pathlib import Path

from .transfer import LABELS, PAIRS, check, controls
from .transfer_run import DOMAINS, MODEL, encode, load_local, receipt, samples, trial

FREEZE = "02eff9ca2888ce6831d0036fc96c94ad2ccf9a85"
OUT = Path(__file__).resolve().parents[1] / "reports/transfer"


def audit(case, record, vocab=None):
    def replay(question, grammar):
        call = next(calls)
        if call["question"] != question or call["grammar"] != grammar:
            raise ValueError("modified input")
        if not (
            0 < call["generated"] <= 4
            and 0 < call["prompt_tokens"] < 1024
            and re.fullmatch("[0-9a-f]{64}", call["input_sha256"])
        ):
            raise ValueError("bad receipt")
        if vocab is not None:
            for k, v in receipt(encode(vocab, question)).items():
                if call[k] != v:
                    raise ValueError("token receipt mismatch")
        return call

    calls = iter(
        [record["selector"], *(arm["call"] for arm in record["arms"].values())]
    )
    expected = trial(case, replay)
    if json.dumps(expected, sort_keys=True) != json.dumps(record, sort_keys=True):
        raise ValueError("record mismatch")


def results(row):
    gold = row["gold"]
    selected = row["selector"]["text"]
    arms = row["arms"]
    scores = {
        f"{name}_{field}": arm[field] == gold
        for name, arm in arms.items()
        for field in ("first", "checked")
    }
    for field in ("first", "checked"):
        scores["adaptive_" + field] = (
            selected in PAIRS and scores[selected + "_" + field]
        )
    scores["hindsight"] = any(scores[k + "_checked"] for k in PAIRS)
    scores["exhaustive"] = check(row["values"], LABELS) == gold
    return scores


def compare(scores, key):
    a = b = c = d = 0
    for row in scores:
        x, y = row["adaptive_checked"], row[key]
        if x and y:
            a += 1
        elif x:
            b += 1
        elif y:
            c += 1
        else:
            d += 1
    p = min(1, 2 * sum(comb(b + c, i) for i in range(min(b, c) + 1)) / 2 ** (b + c))
    return {"both": a, "adaptive_only": b, "other_only": c, "neither": d, "p": p}


def summary(rows):
    scores = [results(row) for row in rows]
    return {
        "n": len(rows),
        "pass": {k: sum(s[k] for s in scores) for k in scores[0]},
        "paired": {
            k: compare(scores, k)
            for k in ("direct_first", "direct_checked", "FG_checked")
        },
        "uniform_checked_wins": sum(
            controls(r["values"]).count(r["gold"]) for r in rows
        ),
        "uniform_pairs": 15 * len(rows),
        "routes": dict(Counter(r["selector"]["text"] for r in rows)),
        "gold": dict(Counter(r["gold"] for r in rows)),
        "prompt_tokens": {
            k: sum(
                (r["selector"] if k == "selector" else r["arms"][k]["call"])[
                    "prompt_tokens"
                ]
                for r in rows
            )
            for k in ("selector", "direct", *PAIRS)
        },
        "generated_tokens": sum(
            call["generated"]
            for r in rows
            for call in [r["selector"], *(a["call"] for a in r["arms"].values())]
        ),
    }


def report(log=OUT / "run.jsonl", models=None):
    raw = log.read_bytes()
    rows = [json.loads(line) for line in raw.splitlines()]
    vocab = load_local(models, True) if models else None
    try:
        for case, row in zip(samples(int(FREEZE[:15], 16)), rows, strict=True):
            audit(case, row, vocab)
    finally:
        if vocab is not None:
            vocab.close()
    domains = {
        k: summary([r for r in rows if r["domain"] == k]) for k in sorted(DOMAINS)
    }
    totals = summary(rows)
    return {
        "freeze": FREEZE,
        "model": MODEL,
        "sha256": hashlib.sha256(raw).hexdigest(),
        "summary": totals,
        "domains": domains,
        "criterion": all(
            pair["adaptive_only"] > pair["other_only"]
            for group in [totals, *domains.values()]
            for pair in group["paired"].values()
        ),
        "cases": [
            {
                "domain": r["domain"],
                "seed": str(r["seed"]),
                "route": r["selector"]["text"],
                "pass": results(r),
            }
            for r in rows
        ],
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--models", type=Path)
    p.add_argument("--log", type=Path, default=OUT / "run.jsonl")
    args = p.parse_args()
    print(json.dumps(report(args.log, args.models), indent=2))
