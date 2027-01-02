"""Replay actual choices, reconstruct inputs and derive the PRISM Challenges v3 explorer."""

import argparse
import hashlib
import json
import re
from collections import Counter
from itertools import product
from pathlib import Path

from .v2_judge import grade
from .v2_report import vocab_for
from .v2_run import receipt, tokens
from .v2_world import DOMAINS, MOVES, STARTS, choose
from .v3_run import MODEL, cases, trial

FREEZE = "f9dff49bfb087c0b8ff49e0bbb5e974d3fd34181"
NONCE = int(FREEZE[:15], 16)
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports/challenges-v3"


def audit(case, row, vocab=None):
    calls = iter([row["generation"], *row["ballots"]])

    def replay(req):
        raw = next(calls, None)
        if not raw or raw["question"] != req:
            raise ValueError("missing or modified input")
        if not (
            0 < raw["generated"] <= (15 if req["mode"] == "wide" else 3)
            and raw["prompt_tokens"] > 0
            and re.fullmatch("[a-f0-9]{64}", raw["input_sha256"])
        ):
            raise ValueError("invalid token receipt")
        if vocab is not None and any(
            raw[k] != v for k, v in receipt(tokens(vocab, req)).items()
        ):
            raise ValueError("token audit failed")
        return {
            k: raw[k] for k in ("answer", "prompt_tokens", "input_sha256", "generated")
        }

    reconstructed = trial(case, replay, NONCE)
    if json.dumps(row, sort_keys=True) != json.dumps(reconstructed, sort_keys=True):
        raise ValueError("trial mismatch")


def switches(ballots, fixed):
    groups = {}
    for b in ballots:
        groups.setdefault(b[fixed], set()).add(b["plan"])
    return sum(len(plans) > 1 for plans in groups.values())


def summarize(case, row):
    ballots = row["ballots"]
    votes = Counter(b["plan"] for b in ballots)
    winners = [p for p, n in votes.items() if n == max(votes.values())]
    optimal = choose(case.view(), ["".join(p) for p in product(STARTS, MOVES, MOVES)])[
        "chosen"
    ]
    grades = {p: grade(case, p) for p in row["proposals"]}
    if not grade(case, optimal)["success"]:
        raise ValueError("checker and judge disagree")
    return {
        "domain": case.domain,
        "title": DOMAINS[case.domain].TITLE,
        "seed": str(case.seed),
        "split": row["split"],
        "difficulty": row["difficulty"],
        "evidence": ballots[0]["question"]["evidence"],
        "stable": len(votes) == 1,
        "label_switches": switches(ballots, "order"),
        "order_switches": switches(ballots, "labels"),
        "votes": {p: votes[p] for p in grades},
        "scores": dict(zip(row["proposals"], row["checker"]["scores"], strict=True)),
        "success": {p: g["success"] for p, g in grades.items()},
        "original": row["original"],
        "plurality": winners[0] if len(winners) == 1 else None,
        "checker": row["checker"]["chosen"],
        "optimal": optimal,
        "ballots": [
            {k: b[k] for k in ("labels", "order", "answer", "position", "plan")}
            for b in ballots
        ],
    }


def aggregate(rows):
    ballots = [b for r in rows for b in r["ballots"]]
    return {
        "episodes": len(rows),
        "ballots": len(ballots),
        "letters": {a: sum(b["answer"] == a for b in ballots) for a in STARTS},
        "positions": [sum(b["position"] == i for b in ballots) for i in range(1, 4)],
        "stable": sum(r["stable"] for r in rows),
        "label_switches": sum(r["label_switches"] for r in rows),
        "order_switches": sum(r["order_switches"] for r in rows),
        "ties": sum(r["plurality"] is None for r in rows),
        "first_pass_A": sum(r["original"][0] == "A" for r in rows),
        "ballot_passes": sum(
            r["success"][b["plan"]] for r in rows for b in r["ballots"]
        ),
        "passes": {
            k: sum(r[k] == r["optimal"] for r in rows)
            for k in ("original", "plurality", "checker", "optimal")
        },
    }


def report(path=OUT / "run.jsonl", models=None):
    records = [json.loads(line) for line in path.read_text().splitlines()]
    vocab = vocab_for(MODEL, models) if models else None
    rows = []
    try:
        for case, row in zip(cases(NONCE), records, strict=True):
            audit(case, row, vocab)
            rows.append(summarize(case, row))
    finally:
        if vocab is not None:
            vocab.close()
    return {
        "freeze": FREEZE,
        "model": MODEL,
        "log_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "summary": aggregate(rows),
        "domains": {
            k: aggregate([r for r in rows if r["domain"] == k])
            for k in sorted({r["domain"] for r in rows})
        },
        "cases": rows,
    }


def render(data):
    return "window.PRISM_V3 = " + json.dumps(data, separators=(",", ":")) + ";\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--models", type=Path, help="Verify input digests with local 7B weights"
    )
    parser.add_argument("--log", type=Path, default=OUT / "run.jsonl")
    parser.add_argument("--write-site", action="store_true")
    args = parser.parse_args()
    data = report(args.log, args.models)
    if args.write_site:
        (ROOT / "docs/challenges-data.js").write_text(render(data))
    print(json.dumps(data, indent=2))
