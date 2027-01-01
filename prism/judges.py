"""Independent scoring functions. No agent or checker imports."""

from datetime import datetime
from fractions import Fraction


def seconds(stamp):
    t = datetime.strptime(stamp, "%H:%M:%S")
    return 3600 * t.hour + 60 * t.minute + t.second


class CameraJudge:
    @staticmethod
    def gold(case, history):
        events = {e.id: e for e in history}
        rules = events["timing"].data
        lo, hi = rules["transit"]
        offsets = set(rules["B_ahead_seconds"])
        if "flash" in events:
            flash = events["flash"].data
            offsets &= {seconds(flash["B"]) - seconds(flash["A"])}

        # Intersect allowed offset intervals for each route.
        def possible(van, item):
            diff = seconds(events[van].issued_at) - seconds(events[item].issued_at)
            return set(range(diff - hi, diff - lo + 1))

        worlds = [
            n
            for n, s in (("stripes", "circle"), ("circle", "stripes"))
            if offsets & possible("north", n) & possible("south", s)
        ]
        if not worlds:
            raise ValueError("Impossible observations")
        return dict(
            action=worlds[0] if len(worlds) == 1 else "abstain",
            recall=worlds == ["stripes"],
            uncertain=len(worlds) > 1,
        )

    @classmethod
    def errors(cls, case, history, answer):
        truth = cls.gold(case, history)
        return compare(
            truth,
            answer,
            dict(
                action="unjustified_elimination"
                if truth["uncertain"]
                else "wrong_identity",
                recall="recall_error",
            ),
        )


class MillJudge:
    @staticmethod
    def gold(case, history):
        records = {e.id: e.data for e in history}
        east = records["pilot"]
        west = records.get("update", records.get("west"))

        def changes(litres, metres):
            a, b = litres
            volume = round(Fraction(100 * (b - a), a))
            if not metres:
                return volume, None
            x, y = metres
            return volume, round(Fraction(100 * (b * x - a * y), a * y))

        et, ei = changes(east["East_L"], east["East_m"])
        ct = ci = None
        if west:

            def combined(unit):
                return [
                    east["East_" + unit][i] + west["West_" + unit][i] for i in range(2)
                ]

            ct, ci = changes(combined("L"), combined("m") if west["West_m"] else None)
        return dict(
            action="company" if west else "east",
            east_total=et,
            east_intensity=ei,
            company_total=ct,
            company_intensity=ci,
            origins=1,
            verified_water=False,
            uncertain=not west,
        )

    @classmethod
    def errors(cls, case, history, answer):
        truth = cls.gold(case, history)
        return compare(
            truth,
            answer,
            dict(
                action="scope",
                origins="dependence",
                verified_water="verification_scope",
                company_intensity="unsupported_intensity"
                if truth["company_intensity"] is None
                else "arithmetic",
            ),
        )


def compare(truth, answer, categories):
    errors = set()
    for k, value in truth.items():
        if k not in answer or type(answer[k]) is not type(value) or answer[k] != value:
            if k == "uncertain":
                errors.add("false_certainty" if value else "excess_uncertainty")
            else:
                errors.add(categories.get(k, "arithmetic"))
    return sorted(errors)
