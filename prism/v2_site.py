"""Static human replay. Never included in the inference process."""

import json

from .v2_judge import matrix, sample
from .v2_policy import observation
from .v2_report import FILES, FROZEN_DOMAINS, NONCE, OUT, ROOT, report
from .v2_world import DOMAINS


def render(folder=OUT):
    data = report(folder)
    records = {
        k: [json.loads(line) for line in (folder / file).read_text().splitlines()]
        for k, file in FILES.items()
    }
    cases = []
    for i, t in enumerate(sample(NONCE, FROZEN_DOMAINS)):
        row = {
            "title": DOMAINS[t.domain].TITLE,
            "text": observation(t.view()),
            "shock": t.shock,
            "payoff": matrix(t),
        }
        for size, logs in records.items():
            raw = logs[i]
            arms = {}
            for name, arm in raw["arms"].items():
                call = raw["calls"][arm["source"]]
                arms[name] = {
                    "aid": call["request"]["aid"],
                    "tokens": call["prompt_tokens"],
                    "plans": arm["proposals"],
                    "pick": arm["pick"],
                    "chosen": arm["chosen"],
                }
            row[size] = {"selector": raw["calls"]["select"]["answer"], "arms": arms}
        cases.append(row)
    payload = {"cases": cases, "totals": data["totals"]}
    return "window.PRISM_PLANS = " + json.dumps(payload, separators=(",", ":")) + ";\n"


if __name__ == "__main__":
    (ROOT / "docs" / "plans-data.js").write_text(render())
