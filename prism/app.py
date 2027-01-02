"""Metadata-driven local Arena. Session state stores only played decisions and a scenario key."""

import os

os.environ["GRADIO_ANALYTICS_ENABLED"] = "False"
import gradio as gr

from .arena import LEVELS, Spec, registry
from .audit import disagreement
from .benchmark import MODES, REPORTS, Provider, aggregate, read, replay, run, run_stage
from .hackorbit import CASES, scenarios
from .inspector import public_view

REFERENCE = "Deterministic reference"
REPLAY = "Replay · Qwen 0.5B"
FULL = "Replay · Qwen 1.5B"
TRIAL = REPORTS / "full.jsonl"
HAS_FULL = TRIAL.exists() and TRIAL.with_suffix(".json").exists()


def recorded_presets(rows):
    """Offer only generated cases with all stages and modes in the archive."""
    cases = {}
    for r in rows:
        if r["variant"] == "generated" and r["world"] in registry.plugins:
            spec = Spec(
                r["world"],
                r["variant"],
                r["seed"],
                r["difficulty"],
                r["skin"],
                r["split"],
            )
            cases.setdefault(spec, set()).add((r["stage"], r["mode"]))
    presets = {}
    for spec, available in cases.items():
        stages = range(1, registry.start(spec).length + 1)
        if all((i, mode) in available for i in stages for mode in MODES):
            title = (
                f"Recorded {spec.skin or spec.split} · {spec.seed} · {spec.difficulty}"
            )
            presets[spec.world, title] = spec
    return presets


RECORDED = recorded_presets(read(TRIAL)) if HAS_FULL else {}
LIVE = "Live inference"
FIRST = next(iter(registry.plugins))


def options(name):
    w = registry.create(name)
    return (
        w.variants
        + ["generated"]
        + ["transfer / " + s for s in w.skins]
        + [title for key, title in RECORDED if key == name]
    )


def scenario(name, variant, seed, level):
    if (name, variant) in RECORDED:
        return RECORDED[name, variant]
    skin = variant.split(" / ")[1] if variant.startswith("transfer / ") else None
    return Spec(name, "generated" if skin else variant, int(seed), level, skin)


def restore(state):
    spec, index, _ = state
    w = registry.start(spec)
    for _ in range(index):
        w.step({})
    return w


def describe(state):
    w = restore(state)
    agent = w.agent()
    return (
        f"### {agent.case.name} · Stage {w.index + 1} of {w.length}\n"
        f"**{agent.case.audience} / {agent.case.purpose}** · {agent.case.task} {agent.case.guidance}",
        agent.visible_history(),
    )


def reset(name, variant, seed, level):
    state = (scenario(name, variant, seed, level), 0, [])
    return render(state)


def render(state):
    w = restore(state)
    return (
        state,
        *describe(state),
        None,
        None,
        None,
        None,
        None,
        gr.update(interactive=False),
        gr.update(interactive=w.index + 1 < w.length),
    )


def advance(state):
    s, i, _ = state
    return render((s, min(i + 1, restore(state).length - 1), []))


def execute(state, kind):
    w = restore(state)
    if kind in (REPLAY, FULL):
        try:
            spec = state[0]
            supplemental = spec.variant in CASES.get(spec.world, {})
            trial = REPORTS / "supplement.jsonl" if supplemental else TRIAL
            batch = replay(w, trial if kind == FULL else REPORTS / "live.jsonl")
        except ValueError as exc:
            raise gr.Error(str(exc))
    elif kind == LIVE:
        provider = Provider()
        if not provider.ready:
            raise gr.Error(
                "Live inference requires PRISM_GGUF or PRISM_URL, PRISM_MODEL and PRISM_API_KEY."
            )
        batch = run_stage(w, MODES, provider)
    else:
        batch = run_stage(w, ["reference"], None)
    answers = {
        r["mode"]: dict(source=kind, model=r["model"], decision=r["answer"])
        for r in batch
    }
    agent = w.agent()
    trace = agent.assess()
    trace["simulation"] = public_view(state[0].world, agent)
    if "prism" in answers:
        proposed = answers["prism"]["decision"]
        diff = disagreement(agent, proposed)
        if diff:
            answers["prism"]["Review differences from the engine"] = diff
        trace["calculations"] = agent.explain(proposed)
    trace["recommendation"] = w.agent().decide()
    trace["claims"] = w.agent().claims()
    return (
        (*state[:2], batch),
        answers.get("direct", {"status": "No baseline inference"}),
        answers.get("prism", answers.get("reference")),
        answers.get("prompted"),
        trace,
        None,
        gr.update(interactive=True),
    )


def verdict(state):
    w = restore(state)
    if not state[2]:
        raise gr.Error("Run this stage first.")
    scores = {r["mode"]: w.verdict(w.index, r["answer"]) for r in state[2]}
    if "reference" not in scores:
        scores["reference"] = w.verdict(w.index, w.agent().decide())
    return scores


def table(rows):
    return [
        [
            g["world"],
            g["mode"],
            f"{g['passed']}/{g['stages']}",
            f"{g['proper_abstain']}/{g['abstain_expected']}",
            f"{g['false_certainty']}/{g['uncertain_expected']}",
            ", ".join(f"{k} × {v}" for k, v in g["errors"].items()) or "—",
        ]
        for g in aggregate(rows)
    ]


def experiment(name, seed, level, count, live):
    if live and not Provider().ready:
        raise gr.Error("Configure local weights or API access before live inference.")
    specs = [Spec(name, "generated", int(seed) + i, level) for i in range(int(count))]
    rows = list(run(specs, MODES if live else ("reference",)))
    return table(rows)


def build():
    start = (Spec(FIRST), 0, [])
    task, history = describe(start)
    with gr.Blocks(title="PRISM Arena", analytics_enabled=False) as app:
        gr.Markdown(
            "# PRISM / Arena\n[Open the five interactive simulations](/arena/) · Evidence-aware decisions · Fictional simulations only. No production guarantees."
        )
        if not Provider().ready:
            gr.Markdown(
                "**Offline** · Use the deterministic reference or saved replays. Live inference requires "
                "`PRISM_GGUF` or `PRISM_URL`, `PRISM_MODEL` and `PRISM_API_KEY`."
            )
        state = gr.State(start)
        with gr.Row():
            name = gr.Dropdown(
                [(registry.create(k).title, k) for k in registry.plugins],
                value=FIRST,
                label="World",
            )
            variant = gr.Dropdown(options(FIRST), value="base", label="Scenario")
            level = gr.Dropdown(
                list(LEVELS), value="medium", label="Generated difficulty"
            )
            seed = gr.Number(value=7, precision=0, label="Generator seed")
        with gr.Tab("Decision lab"):
            with gr.Row():
                kind = gr.Radio(
                    [REFERENCE, REPLAY, FULL, LIVE]
                    if HAS_FULL
                    else [REFERENCE, REPLAY, LIVE],
                    value=FULL
                    if HAS_FULL
                    else REPLAY
                    if (REPORTS / "live.jsonl").exists()
                    else REFERENCE,
                    label="Source",
                )
                clear = gr.Button("Reset", size="sm")
                more = gr.Button("Reveal next event")
                go = gr.Button("Run agents", variant="primary")
            if HAS_FULL:
                gr.Markdown(
                    "Qwen 1.5B covers base, Recorded scenarios and the HackOrbit supplement (press except late-rejection, memory -pdf and cameras narrowed). Qwen 0.5B covers base only. Recorded presets fix their own seed and difficulty. Use the reference or live inference for custom seeds."
                )
            question = gr.Markdown(task)
            with gr.Accordion("Received evidence · arrival order", open=True):
                events = gr.JSON(history, label="Observations", open=1, max_height=255)
            with gr.Row():
                left = gr.JSON(label="Direct LLM")
                right = gr.JSON(label="PRISM")
            with gr.Accordion("Prompted LLM and PRISM evidence trace", open=False):
                prompted = gr.JSON(label="Prompted comparator")
                trace = gr.JSON(
                    label="Source roots by event time · hypotheses · constraints · claims"
                )
            reveal = gr.Button("Reveal verdict", interactive=False)
            result = gr.JSON(label="Independent judge")
            controls = [name, variant, seed, level]
            targets = [
                state,
                question,
                events,
                left,
                right,
                prompted,
                trace,
                result,
                reveal,
                more,
            ]
            name.input(
                lambda n: gr.update(choices=options(n), value="base"), name, variant
            ).then(reset, controls, targets)
            for widget in (variant, level, seed, kind):
                widget.input(reset, controls, targets)
            clear.click(reset, controls, targets)
            more.click(advance, state, targets)
            go.click(
                execute,
                [state, kind],
                [state, left, right, prompted, trace, result, reveal],
                concurrency_limit=1,
            )
            reveal.click(verdict, state, result)
        with gr.Tab("Benchmarks"):
            headers = [
                "World",
                "Mode",
                "Pass / stages",
                "Abstain / required",
                "False certainty / uncertain",
                "Error counts",
            ]
            if HAS_FULL:
                gr.Markdown("### Qwen 1.5B · all 65 scenarios · prompt v2")
                gr.Dataframe(
                    value=table(read(TRIAL) + read(REPORTS / "reference.jsonl")),
                    headers=headers,
                    interactive=False,
                )
            if (REPORTS / "supplement.json").exists():
                gr.Markdown(
                    "### HackOrbit supplement · Qwen 1.5B · 11 additional scenarios"
                )
                gr.Dataframe(
                    value=table(
                        read(REPORTS / "supplement.jsonl") + list(run(scenarios()))
                    ),
                    headers=headers,
                    interactive=False,
                )
            gr.Markdown(
                "### Qwen 0.5B · prompt v1 · canonical stages only\n"
                "0/0 means no eligible stages. Errors can overlap. Blocked selections were withheld."
            )
            saved = read(REPORTS / "live.jsonl")
            gr.Dataframe(value=table(saved), headers=headers, interactive=False)
            gr.Markdown(
                "### New generated batch\nUses the selected world, difficulty and consecutive seeds. "
                "Live runs issue three model calls per stage. Results are session-only."
            )
            count = gr.Slider(1, 10, 3, step=1, label="Seeds")
            live = gr.Checkbox(label="Run live models", value=False)
            run_button = gr.Button("Evaluate batch")
            fresh = gr.Dataframe(headers=headers, interactive=False)
            run_button.click(experiment, [name, seed, level, count, live], fresh)
    return app


if __name__ == "__main__":
    import uvicorn
    from fastapi import FastAPI
    from fastapi.staticfiles import StaticFiles

    server = FastAPI()
    server.mount("/arena", StaticFiles(directory=REPORTS.parent / "docs", html=True))
    gr.mount_gradio_app(server, build(), path="/")
    uvicorn.run(server, host="127.0.0.1", port=int(os.getenv("PRISM_PORT", "7860")))
