"""Compile shareable offline replay data from a complete, re-scored trial."""

import json
from pathlib import Path

from .arena import dataset, registry
from .audit import audit, disagreement
from .benchmark import MODES, REPORTS, read
from .hackorbit import CASES, scenarios
from .inspector import public_view


def export(rows, specs, path, version=2, *, variable="PRISM"):
    specs = list(specs)
    stats = audit(rows, specs, version=version)
    lookup = {
        (r["world"], r["variant"], r["seed"], r["skin"], r["stage"], r["mode"]): r
        for r in rows
    }
    episodes = []
    for s in specs:
        w = registry.start(s)
        stages = []
        seen = 0
        while not w.is_terminal():
            agent = w.agent()
            inputs = agent.visible_history()
            batch = {
                m: lookup[s.world, s.variant, s.seed, s.skin, w.index + 1, m]
                for m in MODES
            }
            results = {
                k: {f: v[f] for f in ("answer", "passed", "errors")}
                for k, v in batch.items()
            }
            decision = agent.decide()
            check = w.verdict(w.index, decision)
            results["reference"] = dict(
                answer=decision, passed=check["passed"], errors=check["errors"]
            )
            stages.append(
                dict(
                    events=inputs[seen:],
                    results=results,
                    gold=batch["direct"]["gold"],
                    recommendation=decision,
                    lab=public_view(s.world, agent),
                    drift=disagreement(agent, batch["prism"]["answer"]),
                    calculations=agent.explain(batch["prism"]["answer"]),
                    trace=agent.assess(),
                )
            )
            seen = len(inputs)
            w.step({})
        episodes.append(
            dict(
                world=s.world,
                variant=s.variant,
                label=CASES.get(s.world, {}).get(s.variant),
                title=w.title,
                case=agent.case.name,
                task=agent.case.task
                + " "
                + (agent.case.guidance if version > 1 else ""),
                audience=agent.case.audience,
                purpose=agent.case.purpose,
                seed=s.seed,
                difficulty=s.difficulty,
                split=s.split,
                skin=s.skin,
                stages=stages,
            )
        )
    payload = dict(model=rows[0]["model"], stats=stats, episodes=episodes)
    path.write_text(
        f"window.{variable} = "
        + json.dumps(payload, ensure_ascii=True, separators=(",", ":"))
        + ";\n"
    )
    return stats


if __name__ == "__main__":
    print(export(read(REPORTS / "full.jsonl"), dataset(), Path("docs/data.js")))
    print(
        export(
            read(REPORTS / "supplement.jsonl"),
            scenarios(),
            Path("docs/supplement.js"),
            variable="SUPPLEMENT",
        )
    )
