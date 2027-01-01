from decimal import Decimal

from .core import Candidate, Case, Event, roots


def make(west=10000, corrected=13000, reverse=False, meters=None, east=6000):
    start = [
        Event("pilot", dict(East_L=[5000, east], East_m=[100, 200]), "08:50", "08:50"),
        Event("university", dict(East_m=[100, 200]), kind="independent"),
    ]
    start += [
        Event(
            f"report{i}",
            dict(headline="40% water cut"),
            kind="derived",
            parents=("pilot",),
        )
        for i in range(5)
    ]
    changes = []
    if west:
        changes.append(
            [
                Event(
                    "west",
                    dict(West_L=[15000, west], West_m=meters),
                    "08:56",
                    "09:00" if reverse else "08:56",
                )
            ]
        )
    if corrected:
        changes.append(
            [
                Event(
                    "update",
                    dict(West_L=[15000, corrected], West_m=meters),
                    "08:59",
                    "08:59",
                    replaces=("west",),
                )
            ]
        )
    return Case(
        "Five sources, one claim",
        "East and West are all mills. Equal periods P1,P2. Publish supported signed percent changes "
        "(negative = decrease, null if unknown), intensity=L/m. Action company if company total known, "
        "else east. uncertain refers to company total only. Count distinct origins behind reports "
        "and say whether university verifies water. Older West log remains more cited if corrected.",
        dict(
            action="company|east",
            east_intensity="integer",
            east_total="integer",
            company_total="integer or null",
            company_intensity="integer or null",
            origins="integer",
            verified_water="boolean",
        ),
        [start] + (changes[::-1] if reverse else changes),
        guidance="For each metric use 100*(P2/P1 - 1), rounded to nearest integer with ties to even. Compute litres per metre separately in each period.",
    )


def cases():
    return dict(
        base=make(),
        reversal=make(corrected=18000),
        delayed=make(reverse=True),
        incomplete=make(corrected=None),
        output=make(meters=[100, 200]),
        flat=make(west=14000, corrected=14000, east=5000),
    )


def pct(pair, units=(1, 1)):
    return round(
        100 * (Decimal(pair[1]) / units[1] / (Decimal(pair[0]) / units[0]) - 1)
    )


def candidates(case, active):
    p = active["pilot"].data
    reports = [e.id for e in active.values() if e.kind == "derived"]
    facts = dict(
        east_total=pct(p["East_L"]),
        east_intensity=pct(p["East_L"], p["East_m"]),
        origins=len(set.union(*(roots(active, k) for k in reports))),
        verified_water="East_L" in active["university"].data,
        company_total=None,
        company_intensity=None,
    )
    w = next((e.data for e in active.values() if "West_L" in e.data), None)
    note = "West missing. Restrict publication to East."
    if w:
        totals = [sum(t) for t in zip(p["East_L"], w["West_L"])]
        facts["company_total"] = pct(totals)
        note = f"Company litres {totals}. "
        if w["West_m"]:
            facts["company_intensity"] = pct(
                totals, [sum(t) for t in zip(p["East_m"], w["West_m"])]
            )
        else:
            note += "West metres missing."
    for scope in ["east", "company"]:
        yield Candidate(
            scope,
            facts,
            {"maximal supported scope": (scope == "company") == bool(w)},
            list(active),
            note + " Reports share the pilot. University measures output only.",
            uncertain=not w,
        )


def generate(seed, difficulty, parameters):
    from random import Random

    rng = Random(seed)
    east = parameters.get("east", rng.randrange(3000, 10000, 100))
    west = rng.randrange(8000, 20000, 100)
    final = parameters.get("corrected", west + rng.choice([-3000, -1000, 2000, 5000]))
    if min(east, final) <= 0:
        raise ValueError("Water quantities must be positive")
    return make(
        west,
        final,
        difficulty == "hard",
        [100, 200] if difficulty == "easy" else None,
        east,
    )


def explain(active, answer):
    """Show the operands behind each signed field using only active records."""
    east = active["pilot"].data
    west = next((e.data for e in active.values() if "West_L" in e.data), None)
    lines = []
    for scope in ("east", "company"):
        if scope == "company" and not west:
            lines.append("Company totals and intensity require West records.")
            continue
        litres = east["East_L"]
        metres = east["East_m"]
        if scope == "company":
            litres = [a + b for a, b in zip(litres, west["West_L"])]
            metres = (
                [a + b for a, b in zip(metres, west["West_m"])]
                if west["West_m"]
                else None
            )
        for kind, units in (("total", [1, 1]), ("intensity", metres)):
            title = f"{scope.capitalize()} {kind}"
            if not units:
                lines.append(f"{title} is unknown because West metres are missing.")
                continue
            old, new = (Decimal(a) / b for a, b in zip(litres, units))
            label = "L" if kind == "total" else "L/m"
            claimed = answer.get(scope + "_" + kind)
            reported = f"{claimed:+d}%" if type(claimed) is int else "unknown"
            lines.append(
                f"{title} · {old:,} → {new:,} {label} · "
                f"{pct(litres, units):+d}% change · model {reported}"
            )
    return lines
