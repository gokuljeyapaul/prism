"""Bounded proposal generation. No judge, trial seed, answer key or realized shock."""

import re

from .v2_world import DOMAINS, MOVES, SHOCKS, STARTS, balance, choose, pairs

SLOT = 96
SETTINGS = {"temperature": 0, "seed": 42, "repeat_penalty": 1.0}
FORMAT = {
    "select": ("[LABC]", 3),
    "short": ("[ABC][XYZ][XYZ]", 5),
    "wide": ("A[XYZ][XYZ] B[XYZ][XYZ] C[XYZ][XYZ] [ABC]", 15),
}
INSTRUCTIONS = {
    "select": "Select ONE tool. L: all six post-shock states before moves. A/B/C: all final pairs under both shocks for that start only. Reply L, A, B or C.",
    "short": "Give your best plan as three letters: start, move if P, move if Q.",
    "wide": "Propose the best move for each shock for EACH start. Output three plans (start, move if P, move if Q) in A B C order. End with the letter of your preferred start.",
}
ARMS = (
    ("direct", "short"),
    ("direct", "wide"),
    ("sham", "short"),
    ("sham", "wide"),
    ("fixed", "wide"),
    ("adaptive", "short"),
    ("adaptive", "wide"),
)


def observation(view):
    lines = [
        view.case.task,
        "Pick start A/B/C before shock P or Q. Then use move X/Y/Z. Maximize the worse final score across shocks. For your chosen start maximize each shock's score separately. Ignore old, even if listed last.",
    ]
    for event in view.history:
        ((k, (x, y)),) = event.data.items()
        lines.append(("old " if event.id == "old" else "") + f"{k}=({x},{y})")
    return "\n".join(lines)


def tool(view, key):
    if key == "-":
        return ""
    if key == "L":
        return "Post-shock states: " + " ".join(
            f"{a}{s}={balance(view, a, s)}" for a in STARTS for s in SHOCKS
        )
    if key not in tuple(STARTS):
        raise ValueError(key)
    d = DOMAINS[view.case.name]
    x = pairs(view)
    return f"Final pairs for start {key}: " + " ".join(
        f"{s}{m}={d.finish(balance(view, key, s), x[m])}" for s in SHOCKS for m in MOVES
    )


def request(view, mode, key="-", matched=False):
    return {
        "evidence": observation(view),
        "mode": mode,
        "tool": key,
        "aid": tool(view, key),
        "instruction": INSTRUCTIONS[mode],
        "slot": SLOT if matched else 0,
    }


def parse(mode, answer):
    if not re.fullmatch(FORMAT[mode][0], answer):
        raise ValueError(f"unexpected {mode} response {answer!r}")
    if mode == "select":
        return answer
    if mode == "short":
        return [answer], answer
    a, b, c, best = answer.split()
    return [a, b, c], dict(zip(STARTS, (a, b, c), strict=True))[best]


def grammar(mode):
    if mode == "wide":
        return 'root ::= "A" [XYZ] [XYZ] " B" [XYZ] [XYZ] " C" [XYZ] [XYZ] " " [ABC]'
    return "root ::= " + FORMAT[mode][0]


def run(view, infer):
    """Share one tool choice. Identical fixed and adaptive requests share a completion."""
    calls = {}

    def ask(name, req):
        raw = infer(req)
        calls[name] = {"request": req, **raw}
        return parse(req["mode"], raw["answer"])

    selected = ask("select", request(view, "select"))
    outputs = {}
    for method, mode in ARMS:
        name = method + "_" + mode
        key = {"fixed": "L", "adaptive": selected}.get(method, "-")
        req = request(view, mode, key, method != "direct")
        if method == "adaptive" and key == "L" and mode == "wide":
            source = "fixed_wide"
            plans, pick = parse(mode, calls[source]["answer"])
        else:
            source = name
            plans, pick = ask(name, req)
        outputs[name] = {
            "source": source,
            "proposals": plans,
            "pick": pick,
            **choose(view, plans),
        }
    return {"calls": calls, "arms": outputs}
