"""Local-only, matched, closed-loop action selection. No judge data crosses infer()."""

import argparse
import hashlib
import json
from pathlib import Path

from .branch import prompt
from .branch_registry import DEFAULT, tracks
from .model import load

SYSTEM = "Choose the optimal action. Reply with exactly one legal letter."
CONFIG = {"temperature": 0, "seed": 42, "max_tokens": 3}
MODELS = {
    "1.5B": [
        (
            "qwen2.5-1.5b-instruct-q4_k_m.gguf",
            "6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e",
        )
    ],
    "7B": [
        (
            "qwen2.5-7b-instruct-q4_k_m-00001-of-00002.gguf",
            "dfce12e3862a5283ccfb88221b48480e58745165de856439950d0f22590580db",
        ),
        (
            "qwen2.5-7b-instruct-q4_k_m-00002-of-00002.gguf",
            "539cf93f78e887edea1c04e2d7d8cdaca9d01dae9c9025bcb8accbe29df3d72a",
        ),
    ],
}


def local(size, root):
    from llama_cpp import LlamaGrammar

    for file, digest in MODELS[size]:
        with (root / file).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError("Unexpected model " + file)
    llm = load(str(root / MODELS[size][0][0]))

    def infer(text, legal):
        grammar = LlamaGrammar.from_string(f"root ::= [{legal}]", verbose=False)
        result = llm.create_chat_completion(
            messages=[
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": text},
            ],
            grammar=grammar,
            **CONFIG,
        )
        return result["choices"][0]["message"]["content"]

    return infer


def run_pair(trial, infer, *, track=DEFAULT):
    spec = tracks[track]
    worlds = {name: spec.world(trial) for name in ("direct", "prism")}
    logs = {name: [] for name in worlds}
    for _ in range(2):
        for name, world in worlds.items():
            text = prompt(world.agent(), name == "prism")
            legal = world.menu()
            answer = infer(text, legal)
            state = world.step(answer)
            logs[name].append(
                {"text": text, "legal": legal, "answer": answer, "state": list(state)}
            )
    return {
        name: dict(turns=logs[name], **spec.score(trial, w.actions))
        for name, w in worlds.items()
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", choices=MODELS)
    parser.add_argument("nonce", type=int)
    parser.add_argument("output", type=Path)
    parser.add_argument("--models", type=Path, default=Path(".models"))
    parser.add_argument("--track", choices=tracks, default=DEFAULT)
    args = parser.parse_args()
    infer = local(args.model, args.models)
    with args.output.open("x") as f:
        for i, (seed, t) in enumerate(tracks[args.track].generate(args.nonce)):
            result = run_pair(t, infer, track=args.track)
            row = dict(
                nonce=args.nonce,
                model=args.model,
                seed=seed,
                goal=t.goal,
                settings=CONFIG,
                system=SYSTEM,
                **result,
            )
            if args.track != DEFAULT:
                row["track"] = args.track
            print(json.dumps(row), file=f, flush=True)
            print(i + 1, t.goal, flush=True)


if __name__ == "__main__":
    main()
