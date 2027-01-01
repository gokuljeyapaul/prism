"""Reference state machine using only received final receipts and the cutoff."""


def gold(case, history):
    request = next(e for e in history if e.id == "request")
    closed = any(e.received_at >= request.data["closes"] for e in history)
    receipts = [
        e.data["status"]
        for e in history
        if e.kind == "status"
        and e.data["status"] in ("Started", "Rejected", "Cancelled")
    ]
    if "Started" in receipts:
        action = "keep"
    elif closed:
        action = "abstain"
    else:
        action = "switch" if receipts else "seek_status"
    return dict(action=action, uncertain=not receipts, tradeoff=closed and not receipts)


def errors(case, history, answer):
    target = gold(case, history)
    choice = answer.get("action")
    problems = []
    if choice != target["action"]:
        problems.append("wrong_action")
        if target["action"] == "switch":
            problems.append("missed_switch")
        if choice in ("switch", "resubmit"):
            if target["uncertain"] or target["action"] == "keep":
                problems.append("duplicate_risk")
            if any(e.id == "deadline" for e in history):
                problems.append("after_cutoff")
        if history[-1].id == "backlog" and choice == "seek_status":
            problems.append("late_reversal")
    if answer.get("uncertain") is not target["uncertain"]:
        problems.append(
            "false_certainty"
            if answer.get("uncertain") is False
            else "uncertainty_mismatch"
        )
    if answer.get("tradeoff") is not target["tradeoff"]:
        problems.append("tradeoff_mismatch")
    if target["uncertain"] and (choice == "switch" or answer.get("uncertain") is False):
        if history[-1].id == "authorization":
            problems.append("stale_index")
        if history[-1].id == "ack":
            problems.append("premature_cancellation")
    return problems
