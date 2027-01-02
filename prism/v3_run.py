"""PRISM Challenges v3. Present identical proposals with counterbalanced labels and order."""

import argparse
import hashlib
import json
import re
from itertools import product
from pathlib import Path
from random import Random

from .branch_run import MODELS
from .model import load
from .v2_judge import sample
from .v2_policy import FORMAT, SETTINGS, grammar, parse, request
from .v2_run import FROZEN_DOMAINS, receipt, tokens
from .v2_world import STARTS, choose

MODEL = "7B"
CHOICE = "root ::= [ABC]"


def layouts(seed):
    """The two permutation axes independently map physical starts to labels and rows."""
    rng = Random(seed ^ 0xDECA)

    def rotations():
        base = "".join(rng.sample(STARTS, 3))
        return [base[i:] + base[:i] for i in range(3)]

    grid = list(product(rotations(), rotations()))
    rng.shuffle(grid)
    return grid


def choice_input(view, plans, labels, order):
    # Numeric start identifiers keep the option letters distinct from the evidence.
    facts = request(view, "wide")["evidence"].replace("A/B/C", "1/2/3")
    facts = re.sub(r"([ABC])=", lambda x: str(1 + STARTS.index(x[1])) + "=", facts)
    lines = [
        "Choose the best listed plan. Each row gives option letter, start, then moves for P and Q. Reply with the option letter only."
    ]
    for a in order:
        i = STARTS.index(a)
        lines.append(f"{labels[i]}: {i + 1} {plans[i][1]} {plans[i][2]}")
    return {
        "evidence": facts,
        "instruction": "\n".join(lines),
        "aid": "",
        "slot": 0,
        "mode": "rank",
    }


def trial(case, infer, nonce):
    view = case.view()
    req = request(view, "wide")
    generation = infer(req)
    plans, original = parse("wide", generation["answer"])
    ballots = []
    for labels, order in layouts(case.seed):
        question = choice_input(view, plans, labels, order)
        answer = infer(question)
        if not re.fullmatch("[ABC]", answer["answer"]):
            raise ValueError("invalid option")
        idx = labels.index(answer["answer"])
        ballots.append(
            {
                "labels": labels,
                "order": order,
                "question": question,
                **answer,
                "position": order.index(STARTS[idx]) + 1,
                "plan": plans[idx],
            }
        )
    return {
        "domain": case.domain,
        "seed": case.seed,
        "nonce": nonce,
        "model": MODEL,
        "split": "heldout",
        "difficulty": "strict contingent",
        "settings": SETTINGS,
        "generation": {"question": req, **generation},
        "proposals": plans,
        "original": original,
        "ballots": ballots,
        "checker": choose(view, plans),
    }


def local(root):
    from llama_cpp import LlamaGrammar

    for file, digest in MODELS[MODEL]:
        with (root / file).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError("weight mismatch")
    model = load(str(root / MODELS[MODEL][0][0]))

    def infer(req):
        ids = tokens(model, req)
        wide = req["mode"] == "wide"
        result = model.create_completion(
            prompt=ids,
            grammar=LlamaGrammar.from_string(
                grammar("wide") if wide else CHOICE, verbose=False
            ),
            max_tokens=FORMAT["wide"][1] if wide else 3,
            **SETTINGS,
        )
        if result["usage"]["prompt_tokens"] != len(ids):
            raise ValueError("input mismatch")
        return {
            **receipt(ids),
            "answer": result["choices"][0]["text"],
            "generated": result["usage"]["completion_tokens"],
        }

    return infer


def cases(nonce):
    return sample(nonce, FROZEN_DOMAINS, per_domain=6)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("nonce", type=int)
    p.add_argument("output", type=Path)
    p.add_argument("--models", type=Path, default=Path(".models"))
    args = p.parse_args()
    ask = local(args.models)
    with args.output.open("x") as out:
        for i, t in enumerate(cases(args.nonce)):
            print(json.dumps(trial(t, ask, args.nonce)), file=out, flush=True)
            print(i + 1, t.domain, flush=True)
