"""Supplemental PDF experiments. Kept separate from the frozen 65-episode trial."""

import argparse
from pathlib import Path

from .arena import Spec
from .audit import audit
from .benchmark import MODES, REPORTS, read, run, save
from .model import Provider

CASES = {
    "press": {
        "rejected": "Final rejection",
        "cancelled": "Cancellation confirmed",
        "cancel-race": "Cancellation race",
        "unresolved": "Silent shop",
        "paraphrase": "Reworded preference",
        "ask-first": "Approval required",
        "stop": "Stop even if late",
    },
    "memory": {
        "visitor-pdf": "Public visitor",
        "research-pdf": "Private researcher",
        "exhibit-pdf": "Spanish exhibit",
    },
    "cameras": {"narrowed": "Blurred flash · offset 6–7"},
}


def scenarios():
    return [
        Spec(name, key, split="supplement")
        for name, cases in CASES.items()
        for key in cases
    ]


def run_trial(path, local):
    specs = scenarios()
    if local:
        provider = Provider()
        if not provider.path:
            raise ValueError("This supplement requires PRISM_GGUF for local inference")
        save(run(specs, MODES, provider=provider), path)
    rows = read(path.with_suffix(".jsonl"))
    return audit(rows, specs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--local",
        action="store_true",
        help="Run the local model. By default only re-audit saved outputs.",
    )
    parser.add_argument("--out", type=Path, default=REPORTS / "supplement")
    args = parser.parse_args()
    print(run_trial(args.out, args.local))
