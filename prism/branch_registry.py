"""Two-turn PRISM Challenges registrations, separate from the staged Arena dataset."""

from collections.abc import Callable, Iterable
from dataclasses import dataclass

from .branch import BranchWorld, Trial
from .branch_judge import evaluate, guarantees, heldout, table


@dataclass(frozen=True)
class Track:
    world: Callable[[Trial], BranchWorld]
    generate: Callable[[int], Iterable[tuple[int, Trial]]]
    score: Callable[[Trial, str], dict]
    guarantees: Callable[[Trial], dict]


DEFAULT = "branch-v1"
tracks: dict[str, Track] = {}


def register(name: str, track: Track):
    if not name or name in tracks:
        raise ValueError(f"Invalid or duplicate PRISM Challenges track: {name!r}")
    tracks[name] = track


register(DEFAULT, Track(BranchWorld, heldout, evaluate, lambda t: guarantees(table(t))))
