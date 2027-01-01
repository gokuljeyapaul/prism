"""Metadata-driven local Arena. Session state stores only played decisions and a scenario key."""

import os

os.environ["GRADIO_ANALYTICS_ENABLED"] = "False"
import gradio as gr

from .arena import LEVELS, Spec, registry
from .benchmark import MODES, REPORTS, Provider, aggregate, read, replay, run, run_stage

REFERENCE = "Deterministic reference"
REPLAY = "Replay · local Qwen"
LIVE = "Live inference"
FIRST = next(iter(registry.plugins))


def options(name):
    w = registry.create(name)
    return w.variants + ["generated"] + ["transfer / " + s for s in w.skins]


def scenario(name, variant, seed, level):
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
        f"**{agent.case.audience} / {agent.case.purpose}** · {agent.case.task}",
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
    if kind == REPLAY:
        try:
            batch = replay(w, REPORTS / "live.jsonl")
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
    trace = w.agent().assess()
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
    return {r["mode"]: w.verdict(w.index, r["answer"]) for r in state[2]}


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
            "# PRISM / Arena\nEvidence-aware decisions · Fictional simulations only. No production guarantees."
        )
        if not Provider().ready:
            gr.Markdown(
                "**Offline** · Use the deterministic reference or saved base replays. Live inference requires "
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
                    [REFERENCE, REPLAY, LIVE],
                    value=REPLAY if (REPORTS / "live.jsonl").exists() else REFERENCE,
                    label="Source",
                )
                clear = gr.Button("Reset", size="sm")
                more = gr.Button("Reveal next event")
                go = gr.Button("Run agents", variant="primary")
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
            gr.Markdown(
                "### Saved experiments\nReference uses the full dataset. LLM results cover canonical stages only. "
                "0/0 means no eligible stages. Errors can overlap. Blocked selections were withheld."
            )
            saved = read(REPORTS / "live.jsonl") + read(REPORTS / "reference.jsonl")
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
    build().launch(
        server_name="127.0.0.1",
        server_port=int(os.getenv("PRISM_PORT", "7860")),
        share=False,
    )
