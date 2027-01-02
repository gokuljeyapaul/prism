"""Frozen-cohort transfer experiment. Optional local CPU inference."""

import argparse
import hashlib
import json
from pathlib import Path
from random import Random

from . import transfer_one, transfer_three, transfer_two
from .transfer import LABELS, SETTINGS, solve
from .v2_run import receipt

DOMAINS = {"one": transfer_one, "two": transfer_two, "three": transfer_three}
MODEL = "Qwen2.5-14B-Instruct-Q4_K_M"
WEIGHTS = [
    "a09ea5e7b1eafb1b30b241726c3cc3c905c96f14ad41e246ffa5f44e53904f68",
    "21b9457d079680d284e90ef69607c4b2d8ef64a09d4729cb7b5e1357bdba41ae",
    "c8d37006760a387a35216e070e6664d7da927f10be8eb870fef2e3d4833d9976",
]


def samples(nonce):
    rng = Random(nonce)
    seen = set()
    for name, domain in sorted(DOMAINS.items()):
        for index in range(6):
            for attempt in range(10000):
                seed = rng.randrange(2**40, 2**63)
                rows = domain.draw(seed)
                if len(rows) != 6:
                    raise ValueError("expected six rows")
                evidence = domain.describe(rows)
                values = [domain.value(row) for row in rows]
                judged = [domain.judge(row) for row in rows]
                if values != judged:
                    raise ValueError("mechanics disagree")
                scores = {
                    k: g - c for k, (ok, g, c) in zip(LABELS, judged, strict=True) if ok
                }
                if not 3 <= len(scores) <= 5 or evidence in seen:
                    continue
                best = max(scores.values())
                if list(scores.values()).count(best) != 1:
                    continue
                seen.add(evidence)
                yield {
                    "domain": name,
                    "index": index,
                    "seed": seed,
                    "split": "heldout",
                    "difficulty": "unique optimum",
                    "rejected": attempt,
                    "evidence": evidence,
                    "values": values,
                    "gold": max(scores, key=scores.get),
                }
                break
            else:
                raise ValueError("sampling exhausted")


def trial(case, infer):
    result = solve(case["evidence"], case["values"], infer, case["seed"])
    return {**case, "model": MODEL, "settings": SETTINGS, **result}


def prompt(question):
    return (
        "<|im_start|>system\nFollow the requested format. Solve accurately.<|im_end|>\n<|im_start|>user\n"
        + question
        + "<|im_end|>\n<|im_start|>assistant\n"
    )


def load_local(root, vocab_only=False):
    from llama_cpp import Llama

    files = [
        root / f"qwen2.5-14b-instruct-q4_k_m-{i:05}-of-00003.gguf" for i in range(1, 4)
    ]
    for file, digest in zip(files, WEIGHTS, strict=True):
        with file.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(f"weight mismatch {file}")
    return Llama(
        model_path=str(files[0]),
        n_ctx=1024,
        n_threads=4,
        n_threads_batch=4,
        vocab_only=vocab_only,
        verbose=False,
    )


def encode(model, question):
    return model.tokenize(prompt(question).encode(), add_bos=False, special=True)


def local(model):
    from llama_cpp import LlamaGrammar

    def infer(question, grammar):
        tokens = encode(model, question)
        output = model.create_completion(
            prompt=tokens,
            grammar=LlamaGrammar.from_string(grammar, verbose=False),
            max_tokens=4,
            **SETTINGS,
        )
        if output["usage"]["prompt_tokens"] != len(tokens):
            raise ValueError("input mismatch")
        return dict(
            question=question,
            grammar=grammar,
            **receipt(tokens),
            text=output["choices"][0]["text"],
            generated=output["usage"]["completion_tokens"],
        )

    return infer


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("freeze")
    p.add_argument("output", type=Path)
    p.add_argument("--models", type=Path, default=Path(".models"))
    args = p.parse_args()
    model = load_local(args.models)
    with args.output.open("x") as out:
        for case in samples(int(args.freeze[:15], 16)):
            record = trial(case, local(model))
            print(json.dumps(record), file=out, flush=True)
            print(case["domain"], case["index"] + 1, flush=True)
