"""Build the static research overview from audited scores and the bibliography."""

import argparse
import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs/research"
REPO = "https://github.com/gokuljeyapaul/prism/blob/main/"
CREDIT = (
    "The initial five motivating scenarios were adapted from problem statements published by HackOrbit (January 1–2, 2027). "
    "We acknowledge HackOrbit for the original problem formulations. PRISM's research framework, implementation, simulations and experimental evaluations are presented as independent work."
)
CHAPTERS = [
    "Foundations",
    "Framework",
    "Methodology",
    "Implementation map",
    "Experiments",
    "Findings",
    "Limitations",
    "References",
    "Research matrix",
]


def read(key):
    return json.loads((ROOT / "reports" / (key + ".json")).read_text())


def outcomes():
    baseline = read("full")["world"] + read("reference")["world"]

    def total(key, field):
        return sum(row[field] for row in baseline if row["mode"] == key)

    seq = read("branch/results")
    policy = read("branch-v2/results")
    rank = read("challenges-v3/results")["summary"]
    transfer = read("transfer/results")["summary"]
    yield (
        "evidence",
        "Evidence-grounded decision-making",
        "Can a model preserve a verified recommendation?",
        "The assisted model received a complete decision. The engine passed every stage on its own. Adding the model introduced errors. The direct model often got the action right while missing required evidence or uncertainty fields. Action labels alone can mislead. All 35 consent stages required an answer, and always requesting status matched 41 of 62 print actions.",
        "Qwen2.5 1.5B · Strict passes per stage",
        total("direct", "stages"),
        [
            (name, total(key, "passed"))
            for name, key in zip(
                ["Direct", "Checklist", "Engine + model", "Engine alone"],
                ["direct", "prompted", "prism", "reference"],
                strict=True,
            )
        ],
        "arena-press",
        "Open the print desk",
        "RESULTS.md",
    )
    yield (
        "sequential",
        "Sequential planning under uncertainty",
        "Do intermediate balances help?",
        "A commitment changes the next state. To pass, plan for the worst case and recover optimally on the realized path. Both tested sizes solved fewer episodes with partial arithmetic assistance.",
        "Qwen2.5 7B · Both steps correct",
        seq["n"],
        [
            (name, seq["totals"][key]["success"])
            for name, key in [
                ("Direct", "large"),
                ("With balances", "large+"),
                ("Symbolic greedy", "greedy"),
                ("Symbolic lookahead", "planner"),
            ]
        ],
        "branch",
        "Make a commitment",
        "branch/README.md",
    )
    yield (
        "contingent",
        "Contingent policy reasoning",
        "Can a checker repair a bad choice?",
        "A plan must cover both futures. Checking the same three direct proposals recovered some solutions. A missing plan stayed missing. With model-selected assistance and checking, the result tied the direct choice.",
        "Qwen2.5 7B · Complete policies",
        policy["n"],
        [
            (label, policy["totals"]["7B"][key]["success"])
            for label, key in [
                ("One direct plan", "direct_short"),
                ("Direct choice of three", "direct_wide"),
                ("Checked direct set", "direct_wide_verified"),
                ("Adaptive + check", "adaptive_wide_verified"),
            ]
        ],
        "plans",
        "Try both futures",
        "branch-v2/README.md",
    )
    n = rank["episodes"]
    yield (
        "consistency",
        "Decision consistency and presentation bias",
        "Does moving an option change the decision?",
        f"Only {rank['stable']} of {n} cases kept the same plan through nine layouts. Decisions changed in {rank['label_switches']}/{3 * n} groups varying letters and {rank['order_switches']}/{3 * n} varying order. Each group compares three layouts. The {rank['ballots']} ballots reuse the same cases. Voting gave no net gain.",
        "Qwen2.5 7B · Complete policies",
        n,
        [
            (label, rank["passes"][key])
            for label, key in [
                ("Original choice", "original"),
                ("Plurality vote", "plurality"),
                ("Checked proposals", "checker"),
                ("Full search", "optimal"),
            ]
        ],
        "challenges-v3",
        "Change the labels",
        "challenges-v3/README.md",
    )
    yield (
        "transfer",
        "Adaptive tool selection",
        "Does choosing the tools help on new problems?",
        (
            "New geometry, timing and conversion tasks shared one goal. Choose the feasible option with the highest gain minus cost. "
            "The model chose two aids per case. A checker ranked two proposals. Adaptive checking beat the prespecified fixed pair overall but missed the across-domain criterion. Gain and cost ranked highest among fixed pairs in a post hoc comparison. "
            "Only four cases differed in correctness across the three fixed pairs. The router chose a successful pair in two of those four. Even with hindsight, choosing among these recorded proposals could solve only 9/18 cases. "
            "A post hoc rule ranked feasible options by gain alone, breaking ties in A–F order. Its first pick solved 17/18 cases. The same checker solved 18/18 using its top two."
        ),
        "Qwen2.5 14B · Correct choices",
        transfer["n"],
        [
            (label, transfer["pass"][key])
            for label, key in [
                ("Direct", "direct_first"),
                ("Checked direct", "direct_checked"),
                ("Adaptive first pick", "adaptive_first"),
                ("Adaptive + check", "adaptive_checked"),
                ("Checked feasibility + gain (prespecified)", "FG_checked"),
                ("Checked feasibility + cost", "FC_checked"),
                ("Checked gain + cost (post hoc best)", "GC_checked"),
                ("Full search", "exhaustive"),
            ]
        ],
        None,
        None,
        "transfer/README.md",
    )


def card(study):
    key, topic, title, body, caption, n, results, route, label, path = study
    bars = "".join(
        f'<div class="bar"><span>{name}</span><b>{value}/{n}</b></div><progress aria-label="{name}" value="{value}" max="{n}"></progress>'
        for name, value in results
    )
    play = f'<a href="../#{route}">{label} →</a>' if route else ""
    return f"""<article id="{key}"><div><span class="tag">{topic}</span><h3>{title}</h3>
    <p>{body}</p><div class="actions">{play}<a href="{REPO}reports/{path}">Study records ↗</a></div></div>
    <figure><figcaption>{caption}</figcaption>{bars}</figure></article>"""


def references():
    source = (DOC / "REFERENCES.md").read_text()
    for line in source.splitlines():
        m = re.match(
            r"\*\*\[(\d+)\]\*\*\s*(.*?)\[([^]]+)\]\((https://[^)]+)\)(.*)", line
        )
        if m:
            number, before, title, url, after = map(escape, m.groups())
            yield f'<details id="ref-{number}"><summary>[{number}] {title}</summary><p>{before}<a href="{url}">{title}</a>{after}</p></details>'


def build():
    html = (ROOT / "tools/research.html").read_text()
    links = [
        f'<a href="@DOC@{k.upper().replace(" ", "_")}.md">{k} ↗</a>' for k in CHAPTERS
    ]
    return (
        html.replace("@STUDIES@", "\n".join(map(card, outcomes())))
        .replace("@REFERENCES@", "\n".join(references()))
        .replace("@LINKS@", "\n".join(links))
        .replace("@DOC@", REPO + "docs/research/")
        .replace("@ROOT@", REPO)
        .replace("@CREDIT@", CREDIT)
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    target = DOC / "index.html"
    if args.check:
        if target.read_text() != build():
            raise SystemExit("Regenerate with python -m prism.publication")
    else:
        target.write_text(build())
