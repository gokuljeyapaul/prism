from .core import Candidate, Case, Event


def make(offsets=(5, 6, 7), flash=7, lower=4, witness="stripes"):
    frames = [
        Event(k, {"clock": cam}, "16:02:" + str(t))
        for k, cam, t in [
            ("circle", "A", 10),
            ("stripes", "A", 14),
            ("north", "B", 23),
            ("south", "B", 26),
        ]
    ]
    stages = [
        frames
        + [
            Event("timing", dict(B_ahead_seconds=offsets, transit=[lower, 11])),
            Event(
                "volunteer", dict(guess=witness + " north"), kind="uncertain witness"
            ),
        ]
    ]
    if flash:
        stages.append([Event("flash", dict(A="16:03:00", B=f"16:03:{flash:02}"))])
    return Case(
        "Which van took the case?",
        "Identify north case. Circle projector, stripes mixer. One case per van, no swaps. "
        "Transit in seconds inclusive. Fixed offset. Recall north only if uniquely missing projector. "
        "Use abstain if unresolved and uncertain=true.",
        dict(action="circle|stripes|abstain", recall="boolean"),
        stages,
    )


def cases():
    return dict(
        base=make(),
        five=make((5,), None),
        six=make((6,), None),
        narrowed=make((6, 7), None),
        relaxed=make(lower=2),
        contrary=make(flash=5, witness="circle"),
    )


def clock(stamp):
    h, m, s = map(int, stamp.split(":"))
    return (h * 60 + m) * 60 + s


def worlds(case, active):
    timing = active["timing"].data
    lo, hi = timing["transit"]
    for offset in timing["B_ahead_seconds"]:
        for north, south in [("circle", "stripes"), ("stripes", "circle")]:
            checks = {}
            if "flash" in active:
                f = active["flash"].data
                checks["flash agrees"] = clock(f["B"]) - clock(f["A"]) == offset
            for van, item in [("north", north), ("south", south)]:
                seconds = (
                    clock(active[van].issued_at)
                    - offset
                    - clock(active[item].issued_at)
                )
                checks[f"{item} to {van} in {seconds}s"] = lo <= seconds <= hi
            yield Candidate(
                north,
                dict(recall=north != "circle"),
                checks,
                [k for k in active if k != "volunteer"],
                f"B minus {offset}s. {', '.join(checks)}. Witness is uncertain.",
            )


def candidates(case, active):
    options = list(worlds(case, active))
    yield from options
    if len({c.action for c in options if all(c.checks.values())}) != 1:
        yield Candidate(
            "abstain",
            dict(recall=False),
            {"identity unresolved": True},
            list(active),
            "Timing cannot resolve identity. Request calibration.",
            (1,),
            True,
        )


def generate(seed, difficulty, parameters):
    from dataclasses import replace
    from random import Random

    rng = Random(seed)
    offset = parameters.get("offset", rng.choice([5, 6, 7]))
    if offset not in (5, 6, 7):
        raise ValueError("offset must be 5, 6 or 7")
    # Sample a real pair of journeys, then project them onto two clock faces.
    t = rng.randint(1, 25)
    gap = rng.randint(2, 6)
    direction = rng.choice(["circle", "stripes"])
    trips = [rng.randint(4, 11), rng.randint(4, 11)]
    times = [t, t + gap, t + offset + trips[0], t + gap + offset + trips[1]]
    if direction == "stripes":
        times[2:] = times[2:][::-1]
    offsets = (offset,) if difficulty == "easy" else (5, 6, 7)
    case = make(
        offsets, offset, witness="stripes" if direction == "circle" else "circle"
    )
    for i, stamp in enumerate(times):
        event = case.stages[0][i]
        case.stages[0][i] = replace(event, issued_at=f"16:02:{stamp:02}")
    if difficulty == "hard":
        rng.shuffle(case.stages[0])
    return case
