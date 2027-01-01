"""Public, post-decision views for the simulator. Never part of model inputs."""

from . import gpu, memory
from .cameras import clock


def camera_view(active):
    rules = active["timing"].data
    low, high = rules["transit"]
    flash = active.get("flash")
    offsets = rules["B_ahead_seconds"]
    allowed = (
        [clock(flash.data["B"]) - clock(flash.data["A"])] if flash else list(offsets)
    )
    worlds = []
    for offset in offsets:
        for north, south in (("circle", "stripes"), ("stripes", "circle")):
            durations = [
                clock(active[van].issued_at) - offset - clock(active[item].issued_at)
                for van, item in (("north", north), ("south", south))
            ]
            worlds.append(
                dict(
                    offset=offset,
                    north=north,
                    times=durations,
                    viable=offset in allowed
                    and all(low <= t <= high for t in durations),
                )
            )
    return dict(allowed=allowed, worlds=worlds)


def public_view(world, agent):
    active = agent.active()
    if world == "cameras":
        return camera_view(active)
    if world == "memory" and "consent" in active:
        return memory.consent_diagnostic(agent.case, agent.history)
    if world == "gpu":
        proposal = "AABBCC"
        if "B2" in active:
            previous = {e.id: e for e in agent.history if e.id != "B2"}
            proposal = gpu.negotiate(previous, proposal)["schedule"]
        return dict(initial=proposal, **gpu.negotiate(active, proposal))
    return {}
