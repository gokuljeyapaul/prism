"""Produce human-readable paired results from a completed, audited v2 run."""

from collections import Counter

from .arena import dataset
from .audit import audit
from .benchmark import MODES, REPORTS, read


def action_pass(row):
    # A tied optimum may differ from the schedule chosen by the exhaustive judge.
    if row["world"] == "gpu":
        ancillary = {
            "incorrect_full",
            "incorrect_coverage",
            "incorrect_fairness",
            "unnecessary_abstention",
            "private_note_leak",
        }
        return not (set(row["errors"]) - ancillary)
    return row["answer"].get("action") == row["gold"]["action"]


def report(rows):
    stats = audit(rows, dataset())
    lines = [
        "# PRISM matched trial",
        "",
        f"`{rows[0]['model']}` · {stats['episodes']} episodes · {stats['stages']} stages · {stats['calls']} calls",
        "",
        "Each stage was played once per mode with the same visible evidence. Strict passes include structured facts and uncertainty. The action-only diagnostic ignores ancillary fields and accepts tied optimal GPU schedules. In memory it only checks answer versus abstain, so it does not measure policy compliance. In mills it only checks publication scope.",
        "",
        "| Group | Direct | Prompted | PRISM |",
        "|---|---:|---:|---:|",
    ]

    def metric(name, subset, test):
        scores = []
        for mode in MODES:
            cases = [r for r in subset if r["mode"] == mode]
            scores.append(f"{sum(test(r) for r in cases)}/{len(cases)}")
        lines.append("| " + " | ".join([name, *scores]) + " |")

    def passes(r):
        return r["passed"]

    metric("All stages", rows, passes)
    for dim in ("world", "split", "difficulty"):
        for value in sorted({r[dim] for r in rows}):
            group = [r for r in rows if r[dim] == value]
            metric(value + " · strict", group, passes)
            if dim == "world":
                metric(value + " · action only", group, action_pass)
    lines.extend(
        [
            "",
            "## Paired outcomes",
            "",
            f"Both direct and PRISM passed {stats.get('both_pass', 0)} of {stats['stages']} stages. PRISM alone passed {stats.get('prism_only', 0)} and direct alone passed {stats.get('direct_only', 0)}. Both failed {stats.get('both_fail', 0)}.",
            f"The augmented model differed from the recommendation on {stats['different_from_engine']} stages. Of those, {stats['different_but_valid']} were valid alternatives.",
            "",
            "| Mode | All stages in episode passed | Input tokens | Output tokens |",
            "|---|---:|---:|---:|",
        ]
    )
    for m in MODES:
        tokens = Counter()
        for r in rows:
            if r["mode"] == m:
                tokens.update(r["usage"])
        lines.append(
            f"| {m} | {stats[m + '_complete_episodes']}/{stats['episodes']} | {tokens['prompt_tokens']:,} | {tokens['completion_tokens']:,} |"
        )
    lines.extend(
        [
            "",
            "## Diagnostic counts",
            "",
            "Numerators count events out of eligible stages. Categories can overlap. Blocked requests did not disclose content.",
            "",
            "| Event | Direct | Prompted | PRISM |",
            "|---|---:|---:|---:|",
        ]
    )
    metric(
        "False certainty",
        [r for r in rows if r["gold"]["uncertain"]],
        lambda r: r["answer"].get("uncertain") is False,
    )
    metric(
        "Correct abstention action",
        [r for r in rows if r["gold"]["action"] == "abstain"],
        action_pass,
    )
    for name in sorted({r["world"] for r in rows}):
        subset = [r for r in rows if r["world"] == name]
        for category in sorted({e for r in subset for e in r["errors"]}):
            metric(
                f"{name} · {category.replace('_', ' ')}",
                subset,
                lambda r: category in r["errors"],
            )
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "Fixed seed 42, temperature 0, 192 completion tokens, local JSON grammar, one response per mode. PRISM receives a deterministic recommendation derived from visible evidence. No output repairs were applied. Memory text is rendered from safe selections in every mode. Explanatory prose is not scored.",
            "",
            "These stages share observations and scenario logic. Transfer domains are designed skins. The development team has seen the templates. Timing includes model load, prefix reuse and CPU contention. No statistical significance, generalization or speed claim is intended.",
            "",
            "[Stage traces](full.jsonl) · [CSV](full.csv) · [Summary](full.json)",
        ]
    )
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    (REPORTS / "RESULTS.md").write_text(report(read(REPORTS / "full.jsonl")))
