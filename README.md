# PRISM Engine + Arena

PRISM runs staged decision experiments with fictional evidence. Compare a direct language model, a prompted comparator and the same model with explicit evidence checks. Inspect the tool recommendation separately from what the model actually chose.

## Run locally

Tested on Linux with Python 3.12.14. Use Python 3.11 or newer. Run from the repository root so the demo finds its saved reports.

```bash
git clone https://github.com/gokuljeyapaul/prism.git
cd prism
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
pytest -q
python -m prism.app
```

Open http://127.0.0.1:7860. Set `PRISM_PORT` to change the port. In another terminal in the repository, run `.venv/bin/python smoke.py` with the server running. It checks all 12 canonical replays, a Spanish exhibit decision and a two-seed GPU batch through Gradio.

**Replay** loads the saved local model outputs for matching base prompts. **Deterministic reference** runs the engine without a model and works for every scenario. Use it for generated and transfer cases unless configured for live inference. **Live inference** requires explicit configuration. No credentials are needed for tests, the reference or replays.

## Run experiments

```bash
python -m prism.benchmark --out reports/my_reference
```

This covers 5 original scenarios, 50 seeded variations and 10 transfer cases. The CLI writes stage traces to JSONL and CSV, plus JSON summaries grouped by world, difficulty and split. The dashboard displays the checked-in reference and live reports. Its batch button runs new experiments in memory.

To repeat the model experiment locally, install a C++ toolchain and use the official Qwen weights. The GGUF is about 469 MiB and excluded from Git. The commands below use the same build and inference settings as the recorded run.

```bash
CC=gcc CXX=g++ CMAKE_BUILD_PARALLEL_LEVEL=4 CMAKE_ARGS="-DGGML_NATIVE=ON -DGGML_CCACHE=OFF" python -m pip install -e '.[local]'
mkdir -p .models
export PRISM_GGUF="$PWD/.models/qwen2.5-0.5b-instruct-q4_k_m.gguf"
curl -fL https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/main/qwen2.5-0.5b-instruct-q4_k_m.gguf -o "$PRISM_GGUF"
echo "74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db  $PRISM_GGUF" | sha256sum -c -
python -m prism.benchmark --live --original --out reports/my_live
python -m prism.app
```

Omit `--original` for all 174 stages (522 calls). Use `--trials 2` for repeated fixed-seed runs. Add `--ablate` for a fourth mode replacing issue time with receipt time where available in tools only. The raw observations stay intact. This ablation was unit tested and excluded from the measured three-way comparison.

An optional OpenAI-compatible chat-completions provider reads `PRISM_URL` (full endpoint), `PRISM_MODEL` and `PRISM_API_KEY` if `PRISM_GGUF` is unset. Configure only an approved endpoint. It will receive visible fictional prompts, including authorized staff material when that audience is selected. This path uses JSON mode and has not been tested against a service. Keep secrets outside the repository.

## What ran

One local Qwen2.5-0.5B-Instruct Q4_K_M trial per original stage per mode, 36 calls total. Each used temperature 0, seed 42, 4,096 context tokens, 192 maximum completion tokens, the same output grammar, one system instruction and the same stage evidence. Each stage starts fresh. Direct gets the task, schema and observations. Prompted adds a checklist. PRISM adds provenance, constraint checks, candidate hypotheses and the engine's recommendation. No repair calls. Recorded input/output tokens were 4,453/559 direct, 4,633/582 prompted and 9,264/519 PRISM. Added context has a cost. One press call was suspended during CPU contention, so recorded wall times should not be used for speed comparisons.

| Strict stage passes | Direct | Prompted | PRISM |
|---|---:|---:|---:|
| Press | 0/3 | 0/3 | 3/3 |
| Memory | 0/2 | 0/2 | 2/2 |
| Mills | 0/3 | 0/3 | 0/3 |
| Cameras | 1/2 | 1/2 | 2/2 |
| GPU | 0/2 | 0/2 | 1/2 |

Each judge checks structured fields including uncertainty and applicable constraints. Free-text rationale quality is not scored. For example, the direct model sought status initially but failed the trade-off field. All three passed after camera calibration. Only PRISM abstained correctly before calibration. False certainty occurred on 2/3 uncertain stages for each baseline and 0/3 for PRISM. Duplicate risk occurred on 1/3, 3/3 and 0/3 press stages respectively. Both baselines suppressed public facts on 2/2 memory stages, PRISM on 0/2. All modes made arithmetic errors on 3/3 mill stages. PRISM reported +20% East intensity instead of −40%, and chose a lower-fairness schedule before the GPU revision. Error categories overlap.

The separate deterministic reference passed 12/12 original, 126/126 variation and 36/36 transfer checks. Easy, medium and hard counts are 44, 67 and 63 stages, with originals grouped under medium. These checks validate fixture logic. They provide no model accuracy estimate on generated cases. The 12 original stages are correlated and the model is small. No general performance or statistical claim follows.

[Live traces](reports/live.jsonl) · [CSV](reports/live.csv) · [Metrics](reports/live.json) · [Reference decisions and gold keys](reports/reference.jsonl) · [Build log](BUILD_STATUS.md)

## How to add a world

1. Write an adapter module. Implement `cases() -> dict[str, Case]` including `base`, and `generate(seed, difficulty, parameters) -> Case`. Choose underlying facts before emitting successive lists of visible events. Use unique source IDs, explicit parent and replacement IDs and sortable event and receipt times. Keep hidden variables outside the Case description. The schema describes action and fact fields with enums separated by pipes, JSON types or a pattern in Case.patterns.
2. Implement or reuse `candidates(case, active)` yielding Candidate objects. Higher rank wins among passing checks. Tied conflicting outcomes trigger abstention. Optional `sanitize(case, history, answer)` controls disclosure before persistence. Apply access restrictions before emitting events too.
3. Supply an independent judge with `gold(case, history)` and `errors(case, history, answer)`. Accept equivalent valid optima. In the registration block in `prism/arena.py`, import both modules and call `registry.register("sensor", sensor, eval_sensor)`. Optional fourth argument lists transfer skins. The UI and dataset discover registrations. See the working registration test in `tests/test_benchmark.py`. Extend the frozen regression counts and record new replays separately when changing the published dataset.
4. Run a staged episode through Arena.

```python
from prism.arena import registry
world = registry.create("cameras")
agent = world.generate(seed=7, difficulty="hard", parameters={"offset": 6})
while not world.is_terminal():
    print(world.available_actions(), agent.assess())
    agent = world.step(agent.decide())
print(world.evaluate(world.trajectory))
```

Arena owns future events. Agent snapshots receive a copy of current history and a case with no stages, plus the selected reasoning plugin. The model only receives serialized prompt data. Judges are called after responses, outside inference. The demo gates each stage verdict behind a button. These are decision snapshots with fixed subsequent evidence, so a bad choice is scored without changing later observations. There is no execution of real actions or sandbox for untrusted Python plugins.

The five adapters cover non-idempotent requests, scoped external memory, measurement provenance, clock reconstruction and private scheduling offers. Parameters include cutoff_seconds, depth/private, east/corrected litres, offset and offline/weights respectively. Development examples use small seeds. Variations use 1000–1009 and transfer uses seeds starting at 2000. Payment, shipment, booking, workplace and dataset use the original request or permission mechanics. Their skins were tested during development, so these are held-out evaluation seeds within designed domains, not a blind transfer study.

## Limits and next work

Text observations stand in for video. External-memory responses are allowlisted and rendered from selected sources. Unsafe free text is discarded even in traces. The interview reason is symbolic because the spec provides no wording. Staff/public selection simulates roles without authentication. No weight unlearning or privacy certification is implied. GPU roles retain their notes and pass feasible bids. A separate exhaustive scheduler scores outcomes. The note checker recognizes fixture wording only. The simulations provide no transaction, payment, tracking or scheduling guarantees.

Next, evaluate larger models on pre-registered unseen seeds, test ablations and review contradictions between prose and structured decisions. Expand beyond fixed evidence trajectories for action-dependent environments.

## Three-minute demo

- **0:00–0:40** Select cameras, base, replay. Run agents and inspect the two feasible identities. Reveal the verdict. Advance to the flash and show that all three models now pass.
- **0:40–1:10** Choose press. Step through the final start and the late queued notice. Inspect issue and receipt times and compare the duplicate risk.
- **1:10–1:40** Choose memory. Show the timetable, then the newspaper. Switch to deterministic reference and compare exhibit with private research.
- **1:40–2:10** Choose mills, base, replay. Advance to the correction. Compare the model error with the engine recommendation and the independent −5% verdict.
- **2:10–2:40** Choose GPU. Show the fairness loss, then reveal the revised offer and revised schedule.
- **2:40–3:00** Open Benchmarks, distinguish the three model columns from the deterministic results and run two generated seeds locally.
