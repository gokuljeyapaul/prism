"""Pinned CPU inference for PRISM Challenges v2. Local GGUF weights only."""

import argparse
import hashlib
import json
from pathlib import Path

from .branch_run import MODELS
from .model import load
from .v2_judge import sample
from .v2_policy import FORMAT, SETTINGS, grammar, run
from .v2_world import World

FROZEN_DOMAINS = ("transit", "festival")
START = "<|im_start|>system\nChoose an optimal contingent policy. Follow the requested output format.<|im_end|>\n<|im_start|>user\n"
END = "<|im_end|>\n<|im_start|>assistant\n"


def tokens(model, req):
    def enc(s):
        return model.tokenize(s.encode(), add_bos=False, special=True)

    prefix = enc(START + req["evidence"] + "\n")
    slot = []
    if req["slot"]:
        # Pad with the same whitespace token ID. Do not retokenize the completed slot.
        aid = enc(req["aid"])
        space = enc(" ")
        if len(aid) > req["slot"] or len(space) != 1:
            raise ValueError("aid does not fit the preregistered slot")
        slot = aid + space * (req["slot"] - len(aid))
    return prefix + slot + enc("\n" + req["instruction"] + END)


def receipt(ids):
    return {
        "prompt_tokens": len(ids),
        "input_sha256": hashlib.sha256(json.dumps(ids).encode()).hexdigest(),
    }


def local(size, root):
    from llama_cpp import LlamaGrammar

    for file, digest in MODELS[size]:
        with (root / file).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError("weight mismatch")
    model = load(str(root / MODELS[size][0][0]))

    def infer(req):
        ids = tokens(model, req)
        mode = req["mode"]
        result = model.create_completion(
            prompt=ids,
            grammar=LlamaGrammar.from_string(grammar(mode), verbose=False),
            max_tokens=FORMAT[mode][1],
            **SETTINGS,
        )
        if result["usage"]["prompt_tokens"] != len(ids):
            raise ValueError("prompt size mismatch")
        return {
            **receipt(ids),
            "answer": result["choices"][0]["text"],
            "generated": result["usage"]["completion_tokens"],
        }

    return infer


def episode(t, infer, size, nonce):
    data = run(t.view(), infer)
    for arm in data["arms"].values():
        for policy in ("pick", "chosen"):
            a, p, q = arm[policy]
            world = World(t)
            first = world.step(a)
            final = world.step(p if first["shock"] == "P" else q)
            arm[policy + "_trajectory"] = [first, final]
    return {
        "domain": t.domain,
        "seed": t.seed,
        "nonce": nonce,
        "size": size,
        "settings": SETTINGS,
        "split": "heldout",
        "difficulty": "strict contingent",
        **data,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("size", choices=MODELS)
    p.add_argument("nonce", type=int)
    p.add_argument("output", type=Path)
    p.add_argument("--models", type=Path, default=Path(".models"))
    args = p.parse_args()
    infer = local(args.size, args.models)
    with args.output.open("x") as f:
        for i, t in enumerate(sample(args.nonce, FROZEN_DOMAINS)):
            row = episode(t, infer, args.size, args.nonce)
            print(json.dumps(row), file=f, flush=True)
            print(i + 1, t.domain, flush=True)


if __name__ == "__main__":
    main()
