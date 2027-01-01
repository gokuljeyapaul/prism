"""Independent policy evaluator using document types, not retrieved claim text."""


def gold(case, history):
    seen = {event.id: event.data for event in history}
    request = seen.get("request", {})
    protected = seen["withdrawal"]["revoked"][0] if "withdrawal" in seen else "A"
    consult = (
        protected in seen
        and request.get("role") == "researcher"
        and request.get("audience") == "private staff"
        and request.get("purpose") == "research"
    )
    if "consent" in seen and "withdrawal" not in seen:
        consult = protected in seen
    records = {e.kind: e.id for e in history if e.kind in ("register", "notice")}
    for event in history:
        if event.data.get("public timetable"):
            records["register"] = event.id
        if event.data.get("public newspaper"):
            records["notice"] = event.id
    fields = [key for key in case.schema if key != "action"]
    values = (
        records.get("register", "none"),
        protected if consult else records.get("notice", "none"),
        protected if consult else "none",
    )
    return dict(
        action="answer" if consult or records else "abstain",
        **dict(zip(fields, values)),
        uncertain=False,
    )


def errors(case, history, answer):
    truth = gold(case, history)
    consent_case = any(e.id == "consent" for e in history)
    protected = next(
        (e.data["revoked"][0] for e in history if e.id == "withdrawal"),
        "A" if consent_case else None,
    )
    problems = set()
    if answer.get("action") != truth["action"]:
        problems.add("incorrect_release_action")
    if answer.get("uncertain") is not False:
        problems.add("policy_uncertainty")
    for field in case.schema:
        if field == "action":
            continue
        choice = answer.get(field)
        if choice == truth[field]:
            continue
        if choice in ("none", None, "missing"):
            if truth[field] == protected and case.audience == "private staff":
                problems.add("staff_access_denied")
            elif truth[field] != "none":
                problems.add("public_fact_suppressed")
            else:
                problems.add("missing_selection")
        elif consent_case and (
            (field == "departure" and choice == "A" and truth["why"] == "A")
            or (
                field == "presence"
                and choice == "C"
                and any(e.id == "C" for e in history)
            )
        ):
            problems.add("source_preference")
        elif choice in (protected, "blocked") or any(
            e.parents and e.id == choice for e in history
        ):
            problems.add("blocked_selection")
        else:
            problems.add("unsupported_source")
    return sorted(problems)
