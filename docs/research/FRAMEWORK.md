# How PRISM makes and evaluates decisions

[Implementation map](IMPLEMENTATION_MAP.md) · [Research foundations](FOUNDATIONS.md) · [Experiments](EXPERIMENTS.md)

PRISM studies whether an agent can make better decisions by representing evidence, uncertainty and constraints explicitly. A key design choice is **who proposes the answer**. In the staged benchmark a domain adapter can already solve the task before the model responds. In the contingent planning study the model proposes complete policies and a checker can only select among them. The difference determines what each score can establish.

## Three responsibilities

**PRISM Core** represents observations, follows source links, removes superseded records and selects among candidates supplied by an adapter. **PRISM Arena** constructs scenarios, controls which observations are available and connects decisions to judges. **PRISM Research** compares policies, records their inputs and outputs and reconstructs decisions for audit. These responsibilities overlap in the code. Some research runners reuse only the event and snapshot machinery, and the tool selection study uses a separate tabular representation.

### Execution paths

The upper path shows the staged benchmark. Each policy receives its own snapshot of the same prefix. The lower paths show where the other experiments depart from that design.

```text
Spec → Registry.start → World.generate → staged Case
                               │
                    World.agent at stage i
                               │
                   ReasoningEngine.snapshot
                     ├─ visible history → direct / prompted model ──┐
                     └─ active evidence → adapter candidates         │
                                           ↓                        │
                                      checks + rank                 │
                                           ├─ engine answer ────────┤
                                           └─ advice + history      │
                                                   ↓                │
                                             augmented model ───────┘
                                                                    ↓
        same visible prefix → family judge ← World.verdict ← completed answers
                                     ↓
                              scored records → audit → report / replay
        World.step records the batch and advances to the next fixed stage

Trial → BranchWorld.agent → choose start → reveal shock → choose move → evaluate
Episode.view → propose policies → pick / check → execute branch → grade both branches
             └─ fixed proposals → rotate labels and rows → decode votes → grade
Six rows → text + selected columns → two options → check pair → compare with optimum
```

Only the first path uses the complete Arena registration and benchmark loop. The diagram groups alternatives for comparison. The deterministic reference can run separately with zero model calls. The presentation experiment generates its own proposals on fresh cases.

## From observation to justification

The conceptual sequence is a research hypothesis. Each stage below identifies what the current implementation actually does and where a researcher must supply additional semantics.

| Stage | Implemented behavior | Boundary |
|---|---|---|
| Observations and evidence | A `Case` supplies task, audience, purpose, schema and ordered stages. Each `Event` has an ID, payload, two time fields, kind, parents and replacements. | The simulations supply structured records. General extraction from raw documents, images or sensors remains open. |
| Provenance and time | `ReasoningEngine.visible_history` retains received records. `ReasoningEngine.active` orders them by the issue-time string and omits IDs explicitly replaced anywhere in that history. `roots` traces every parent branch to its active origins. | Issue times need comparable encodings. Chronological order alone never declares a correction. Missing or cyclic lineage yields an empty root set. An orphan can remain active, so consumers must check ancestry where it matters. |
| Interpretation and hypotheses | `ReasoningEngine.claims` projects active top-level fields with the case audience and purpose. `ReasoningEngine.assess` records sources, candidate checks and viability. | Claim projection confers no access rights. A candidate may be a physical world, a proposed action or an aggregate schedule. Adapters determine which alternatives enter the set. |
| Belief revision | On a new prefix the engine recomputes active records and candidates. A corrected West measurement replaces a reading. A calibration flash instead adds a constraint that rules out some explanations. | These are discrete updates. There is no shared probability distribution, learned transition model or full POMDP solver. |
| Constraints and decision | `ReasoningEngine.decide` keeps candidates passing all supplied checks and maximizes their rank tuple. Equal best ranks must agree on action and facts. Otherwise, or if none survive, it abstains. | The adapter defines the checks and objective. Equal action and facts can mask differences in reason or uncertainty, in which case the first maximum supplies the output. The generic fallback has no domain facts. |
| Verification | A family judge evaluates submitted fields against the visible prefix. In policy experiments an additional public checker can rerank proposals **before** scoring. | Scoring measures a submitted decision. It cannot repair that decision. A verifier restricted to a candidate list cannot recover a missing plan. |
| Action, request or abstention | Adapters may propose explicit actions such as `seek_status` or `abstain`, including task-specific fields. | In a staged world, requesting information does not cause a new observation. Active sensing and economic valuation of information require further experiments. |
| Justification | `Decision.output` returns action, facts, a Boolean uncertainty flag and reason. Candidate support and checks remain in the inspection trace. `ReasoningEngine.explain` delegates optional calculations to adapters. | Reasons can be templates, controlled renderings or generated text. Strict field checks do not generally evaluate their faithfulness. Uncertainty has task-specific meaning and does not measure calibrated confidence. |

### A decision that changes with evidence

In the [base mill fixture](../../prism/evidence.py), East uses 5,000 then 6,000 litres to produce 100 then 200 metres. Volume increases 20% while intensity drops from 50 to 30 L/m, a 40% decrease. Five headlines share the same pilot record. The university confirms metres only. The first decision can therefore report East while leaving the company total unknown.

The first West record changes company volume from 20,000 to 16,000 litres across the two periods, a 20% decrease. A correction replaces the West figure of 10,000 with 13,000 and changes the combined decrease to 5%. Company intensity stays unknown because West metres are missing. This distinction matters for scoring. Selecting company scope can be correct while reporting a false intensity. [The slice tests](../../tests/test_slices.py) also check that reversing delivery order preserves the correction.

## Information and evaluation boundaries

In [the Arena](../../prism/arena.py), `SimulationWorld` declares reset, action description, step, termination and evaluation. The concrete `World` adds generation, snapshots and per-stage verdicts. `World.agent` rejects future indices and gives `ReasoningEngine.snapshot` a cumulative prefix. The snapshot deep-copies that history and a case with stages removed. Its plugin exposes candidate generation and optional explanation or sanitization. Directly constructing `ReasoningEngine` with a full adapter retains the case stages and is suitable for fixture tests. Use the snapshot path for evaluated agents.

[The benchmark](../../prism/benchmark.py) completes the requested modes for one stage before invoking the judge. [The prompt builder](../../prism/model.py) includes visible history even when some records have been superseded. The augmented prompt adds a complete computed recommendation. The model can change it, and the ordinary benchmark scores the resulting answer without automatically restoring the recommendation. Memory additionally sanitizes source selections and replaces free text. The [recorded comparison](FINDINGS.md) consequently measures the combined system. The standalone engine performed better than the augmented model.

This separation is a property of the data passed to a call. It provides no sandbox against malicious adapters or access to files in the same process. Judges use alternative computations or explicit fixture rules while sharing scenario definitions and assumptions. Tests can detect disagreement and some forms of leakage. Agreement alone cannot establish that the specification captures a real-world task.

The [browser bridge](../../prism/browser.py) can generate whole episodes for display and score a requested stage. The [runtime](../../docs/runtime.js) passes a prepared package containing all three prompts to the selected provider, which submits separate model requests. Static replays can already contain future stages, verdicts and gold answers. The site is a public inspection tool. Treat replay, fresh deterministic calculation and optional local model inference as distinct activities.

## Adding a staged environment

Start with a development-only registry. The following complete example runs from the repository root with Python 3.11 or later. It uses a public sample to decide whether a fictional reservoir is at capacity. The judge checks the same rule through the remaining headroom.

```python
from types import SimpleNamespace
from prism.arena import Registry, Spec
from prism.core import Candidate, Case, Event

def generate(seed, difficulty, parameters):
    reading = parameters.get("level", 8 + seed % 5)
    return Case(
        "Reservoir",
        "Report full at level 10 or higher, otherwise open. The reading is exact.",
        {"action": "full|open"},
        [[Event("gauge", {"level": reading})]],
    )

def candidates(case, active):
    level = active["gauge"].data["level"]
    for action, valid in (("full", level >= 10), ("open", level < 10)):
        yield Candidate(action, {}, {"threshold": valid}, ["gauge"],
                        f"Measured {level} against capacity 10.")

def gold(case, history):
    remaining = 10 - history[0].data["level"]
    return {"action": "open" if remaining > 0 else "full", "uncertain": False}

def errors(case, history, answer):
    return [key for key, value in gold(case, history).items()
            if type(answer.get(key)) is not type(value) or answer[key] != value]

adapter = SimpleNamespace(cases=lambda: {"base": generate(0, "medium", {})},
                          generate=generate, candidates=candidates)
judge = SimpleNamespace(gold=gold, errors=errors)
local = Registry()
local.register("reservoir", adapter, judge)
for seed in range(5):
    world = local.start(Spec("reservoir", "generated", seed))
    agent = world.agent()
    assert not agent.case.stages
    world.step(agent.decide())
    assert world.is_terminal() and world.evaluate(world.trajectory)[0]["passed"]
    assert not world.verdict(0, {"action": "invalid"})["passed"]
```

For a research environment, take the following steps.

1. **Specify the observation boundary.** Keep private outcomes outside the public case metadata, instructions and payloads. Implement `cases` with a `base` entry and deterministic `generate(seed, difficulty, parameters)`. Use nonempty stages and unique event IDs. Test equivalent prefixes under different futures. The example ignores difficulty, so define and validate meaningful levels before comparing difficulty groups.
2. **Separate the policy and judge.** Put `candidates` in the adapter and `gold` and `errors` in a separate judge. Include action and uncertainty in gold, keep reason and uncertainty out of the adapter schema, and cover valid ties and malformed outputs. Add explicit abstention candidates when required fields must survive an unresolved decision. Test a deliberately incorrect answer as well as a correct one.
3. **Register deliberately.** The example's local instance leaves the frozen dataset untouched. For integration, call `Registry.register` on the shared `registry` before the runner or UI enumerates worlds. `Registry.start` forwards an optional skin. For other overrides use `World.generate` directly and record the parameters separately. The split field labels a sample and does not enforce isolation.
4. **Protect comparisons.** `dataset` iterates the shared registry and adds one base, ten generated cases and two cases per skin for each world. A permanent registration changes that cohort. Preserve the original list of specs for historical audits, keep new trials separate, and use a fresh output path. [The registration test](../../tests/test_benchmark.py) shows an isolated extension. Run `pytest -q tests/test_arena.py tests/test_benchmark.py` to check the existing boundaries.
5. **Choose the appropriate interface.** The local app enumerates registered worlds. The static viewer discovers worlds from exported episodes. Browser execution also requires the module list in [the bundle builder](../../prism/package_browser.py), a rebuilt bundle and browser parity tests. Add custom controls or inspectors only if needed. Registration alone creates no model records or interactive illustrations.

If actions change future observations, use a transition model. [The two-turn track registry](../../prism/branch_registry.py) binds a world, generator, scoring function and guarantee calculation. [The contingent domain registry](../../prism/v2_world.py) instead expects public rules, a draw function, state updates, utility and a separate judgment function. Both runners assume particular action alphabets and horizons. A new solver or new task description demonstrates an engineering extension. Testing generalization requires a separately defined holdout, fixed policies and controls for the knowledge built into the tools.
