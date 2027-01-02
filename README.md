# PRISM — Reasoning Beyond the Prompt

An extensible framework for evidence-grounded AI reasoning, uncertainty-aware decision-making, and systematic evaluation across diverse environments.

[Research overview](https://gokuljeyapaul.github.io/prism/research/) · [Research report](PRISM_RESEARCH_REPORT.md) · [Implementation map](docs/research/IMPLEMENTATION_MAP.md) · [Open the Arena](https://gokuljeyapaul.github.io/prism/)

**Core** represents evidence and checks domain proposals. **Arena** runs simulations. **Research** compares the contributions of models, tools and verification. The original problems came from HackOrbit. PRISM is independent.

## Adaptive tool selection across domains

[Inspect the 14B pilot](reports/transfer/README.md). A model selected pairs of tools on fresh geometry, time and conversion tasks. The study did not meet its cross-domain improvement criterion.

## Evidence-grounded decision-making

PRISM runs staged decision experiments with fictional evidence. Compare a direct language model, a prompted comparator and the same model with explicit evidence checks. Inspect the tool recommendation separately from what the model actually chose.

## [Decision consistency · Does the label change the decision?](https://gokuljeyapaul.github.io/prism/#challenges-v3)

A ferry must be booked before passenger demand is known. Would you still choose the same plan if someone changed its letter or moved it down the list? Test this with recorded local Qwen2.5 7B decisions. The replay keeps the proposals fixed. [Results, protocol and reproduction](reports/challenges-v3/README.md).

Historical study identifiers and frozen protocols are preserved for reproducibility.

## Contingent policy reasoning

[Read the 24-episode study](reports/branch-v2/README.md) or open **Benchmarks → Contingent policy reasoning**. Compare one versus three proposals, direct evidence versus token-matched controls and model-selected tools, and the same candidates before and after symbolic checking. Try your own plan for both shocks. Direct 7B and adaptive 7B with checking each solved 2/24. Checking the direct proposals solved 4/24. The complete symbolic search solved 24/24. [Audit or repeat the local runs](reports/branch-v2/METHOD.md).

## Sequential planning under uncertainty

[Explore the results](reports/branch/README.md) or open **Benchmarks → Sequential planning under uncertainty**. Make an irreversible choice, observe the shock and recover. The 24 frozen test episodes cover mural layout and console calibration. The models see raw events with or without a partial arithmetic aid. No recommended action is supplied. The paired runs compare local Qwen2.5 1.5B and 7B with each other, uniform play and two symbolic controls. These episode scores are separate from the original 174-stage trial. [Run and audit the track](reports/branch/METHOD.md).

Sequential planning under uncertainty presents a fresh, unordered snapshot each turn. Retained events can appear in a different order on turn two. At the best start, the two shocks always have different optimal moves. A fixed move can still match the best worst-case score in 8 of 12 mural episodes and 0 of 12 console episodes. Finish requires the best score for the shock that actually occurs.

## [Open PRISM on GitHub Pages](https://gokuljeyapaul.github.io/prism/)

Start with **Story** to decide what to do about a missing print order. Follow the ten short chapters at your own pace, or select **Listen to the story** and the guide will advance with the narration. Select **Open simulation** to inspect the original observations. The final chapter sets up a new water experiment. See the [latest release videos](https://github.com/gokuljeyapaul/prism/releases/latest).

Each tab has a three- or four-step guide. Expand **How to use** for details. Choose **Light**, **Dark** or **High contrast** in the header. The preference stays in this browser when storage is available. A [plain-text guide for LLMs](https://gokuljeyapaul.github.io/prism/llms.txt) links to the transcript and evidence.

In **Replay**, choose **Play responses → Reveal verdict → Next evidence**. The final verdict offers **Restart case**. The separate Next evidence button lets you skip a verdict.

**Simulations** and **Research Lab** share one stage, evidence stream, inference selector and independent evaluator. Start with Replay for immediate results. Select Live to download a model on the current device. Under Research Lab, change a seed, difficulty or parameter and select Generate case. For example, set East P2 to 6000 and corrected West P2 to 18000 under Water, choose medium and inspect the company total at stage 3. Preview controls inside the graphics leave model inputs unchanged.

| Selection | Execution | If unavailable |
|---|---|---|
| Replay · Qwen 1.5B | Exact saved comparison for the selected case and stage | Disabled on custom cases |
| Engine alone | Python core and judge via Pyodide 0.27.7 | Retry after checking the network |
| Live · SmolLM2 360M or Qwen2.5 0.5B | WebLLM 0.2.89 runs Direct, Prompted and PRISM separately on the same browser GPU | Matching recording for published cases, engine alone for custom cases if Pyodide is available |

The result badge and session export identify what actually ran. Three complete responses are required for a live comparison. Malformed model JSON is scored as a failure. A transport or initialization failure discards the batch and labels the fallback. Reveal verdict records each result for this tab in Research Lab. Export JSON before reloading. Benchmarks shows the original evaluated datasets and the separate PRISM Challenges series. Live browser trials use different weights and runtime from the archived 1.5B trial. No live scores are pooled with the archive.

Use a recent WebGPU-capable browser on HTTPS or localhost with sufficient free graphics memory. The first live run retrieves runtime assets from jsDelivr, model libraries from GitHub and approximately 204 MB or 278 MB of weights from Hugging Face and its CDN. Browser caching and speed vary. Three calls can be slow. Cancel stops the active worker. Both included providers run locally without inference APIs or credentials. The site includes fictional outcomes for replay, so it is suitable for a demonstration and cannot enforce blind testing or real access control.

To run the same frontend locally with Python's standard library, use

```bash
python3 -m http.server 7862 --bind 127.0.0.1 --directory docs
```

Open http://127.0.0.1:7862/. Replay works with no external network when served locally. Pyodide and live inference need initial download access. The optional Gradio console below is a separate local application.

### Swap inference providers

The browser keeps adapter selection in [providers.js](docs/providers.js), independent of the simulation registry. To add a WebLLM model, add its prebuilt ID and display label to the models array and verify support for structured generation and the context length. For another runtime, register a trusted adapter before viewer.js loads. Use a unique ID other than replay or engine.

```js
window.PRISMProviders.set("my-local-runtime", {
  label: "My local runtime",
  help: "Uses the installed local CPU runtime.",
  async run({system, prompts, settings, schema}, progress, signal) {
    const outputs = {};
    for (const [mode, prompt] of Object.entries(prompts)) {
      signal.throwIfAborted();
      progress("Running " + mode);
      // Implement this function with your runtime. Use a fresh chat per call.
      outputs[mode] = await localCompletion({system, prompt, settings, schema, signal});
    }
    return outputs;
  }
});
```

Return raw JSON **strings** for direct, prompted and prism. Respect the signal and bound runtime, reject on infrastructure failure, and never silently substitute model outputs. Use identical settings for every arm. The Python bridge builds inputs from visible events and applies source restrictions and scoring after the responses arrive. Keep credentials and private data off Pages. The adapter boundary assumes trusted code. Never put a secret in a static client.

### Publish and verify

The public repository uses GitHub Actions as its Pages source. The [workflow](.github/workflows/pages.yml) checks the engine bundle and scripts, then publishes only docs from main. Run `python -m prism.package_browser` after changing Python modules included in the browser. Commit the regenerated docs/engine.json with the source changes. Run `python -m prism.export_demo` when changing saved replay displays.

With Playwright and Chromium installed, run `python tests/browser_smoke.py` and `python tests/research_smoke.py` against the running local Gradio server. The research test downloads Pyodide and substitutes a controlled WebLLM test double to check fallback and cancellation. To verify real model execution, choose Live in a compatible browser, click Run live, wait for all three arms and confirm the result badge says Live before interpreting the verdict.

### Release recordings

The [release workflow](.github/workflows/release.yml) runs on a new `v*` tag, a published release, or manual dispatch with an existing tag. Use a reviewed commit that contains the recorder. A new version tag creates a release after checks pass. Publishing manually makes the release visible before recording finishes. Retries fill missing attachments and preserve existing files. The isolated recording job runs the tests before recording. Only the publishing job can write to releases.

- **PRISM-tour.mp4** is the three-minute guided story recorded in Playwright. The narration covers the challenge, implementation, model comparison, limitations and how to reproduce a change. Captions are burned in and **PRISM-tour.srt** is provided separately.
- **PRISM-all-cases.mp4** is a silent, chaptered walkthrough. Playwright steps through the recorded trial and supplement, reveals each verdict, and captures the live interface with a filming layout. The encoder holds each stage for five seconds. This covers every case in the historical trial and supplement. Neither recording includes the PRISM Challenges series or generates fresh model responses.
- **coverage.json** indexes each case and stage by start time in seconds. Case indices in the cases array are zero-based. Stage records use one-based case and stage numbers.

To regenerate locally on Linux with FFmpeg and ffprobe installed, from the repository root run

```bash
python -m pip install -e . playwright==1.56.0
python -m playwright install chromium ffmpeg
python tools/record.py --out dist
```

Use `--only tour` or `--only cases` for a single recording. Set `PRISM_CHROMIUM` to a local Chromium executable if needed. For a missing attachment on an existing tag, run `gh workflow run release.yml --ref main -f tag=v0.1.0` with the relevant tag. The release job uses the checked-in synthetic narration rendered locally with Kokoro v1.0 (af_heart). When the story or benchmark changes, review the script in tools/narration.txt, docs/voice.mp3 and docs/timing.json together before tagging. The three sentence timings per chapter drive the story and the recording.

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

Open http://127.0.0.1:7860/arena/ for the visual simulations or http://127.0.0.1:7860/ for Gradio. Set `PRISM_PORT` to change the port. In another terminal in the repository, run `.venv/bin/python smoke.py` with the server running. It checks all 12 canonical replays, the withdrawal supplement, a Spanish exhibit decision and a two-seed GPU batch through Gradio.

**Replay** loads saved responses. Qwen 1.5B includes every dataset scenario. Use the Recorded presets in the scenario menu. The earlier 0.5B run covers base prompts only. **Deterministic reference** runs the engine without a model and works for every scenario. Use it for generated and transfer cases unless configured for live inference. **Live inference** requires explicit configuration. No credentials are needed for tests, the reference or replays.

## HackOrbit experiments

The [supplement](reports/HACKORBIT.md) adds 11 scenarios and 30 stages. It has its own score filter and leaves the published trial unchanged. The viewer uses browser-side exercises on received observations. Local experiments reset on each stage and never alter a saved response. The role selector switches between fictional scenarios. It provides no security boundary.

- Press lets visitors preview a poster, replay elapsed time, try actions and compare an event’s issue and arrival times. The policy parser covers a small English vocabulary. Stop and renewed approval are separate labeled cases.
- Memory traces the mixed caption through translations and the cache. Compare a speaker-name filter with field permissions across three roles. The diagnostic marks exposure by field without printing the story.
- Water traces five reports to a shared pilot and compares total litres and litres per metre. Explore the effect of a replacement log. Chart values are approximate. The evaluation uses whole percentages rounded to nearest even.
- Cameras uses the four stills supplied on page 7 of the HackOrbit AI problem statements for the matching observations. Models receive text only. Adjust the offset and inspect both journeys together.
- GPU lets you score draft calendars and replay deterministic delegates responding to public bids. Replay starts from the original proposal or preceding agreement. Private notes stay local. The language model separately sees the offers and proposes a schedule. The exchange is independent of the model trial.

Run `python -m prism.hackorbit` to re-audit the supplement. With local inference configured, `python -m prism.hackorbit --local --out reports/my_trial` runs 90 new calls. Use a new output prefix for each run. Existing results are protected. For optional browser checks install Playwright with `python -m pip install playwright` and Chromium with `python -m playwright install chromium` if needed. Run `python tests/browser_smoke.py` and `python tests/guide_smoke.py` with the local app running.

## Run experiments

```bash
python -m prism.benchmark --out reports/my_reference
```

This covers 5 original scenarios, 50 seeded variations and 10 transfer cases. The CLI writes stage traces to JSONL and CSV, plus JSON summaries grouped by world, difficulty and split. The dashboard separates the deterministic run, the first 0.5B experiment and the full 1.5B experiment. Its batch button runs new experiments in memory.

To repeat the model experiment locally, install a C++ toolchain and use the official Qwen weights. The GGUF is about 1.04 GiB and excluded from Git. The commands below use the same build and inference settings as the recorded run.

```bash
CC=gcc CXX=g++ CMAKE_BUILD_PARALLEL_LEVEL=4 CMAKE_ARGS="-DGGML_NATIVE=ON -DGGML_CCACHE=OFF" python -m pip install -e '.[local]'
mkdir -p .models
export PRISM_GGUF="$PWD/.models/qwen2.5-1.5b-instruct-q4_k_m.gguf"
curl -fL https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/main/qwen2.5-1.5b-instruct-q4_k_m.gguf -o "$PRISM_GGUF"
echo "6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e  $PRISM_GGUF" | sha256sum -c -
python -m prism.benchmark --live --out reports/my_live
python -m prism.audit reports/my_live.jsonl
python -m prism.app
```

The full run covers 174 stages (522 calls). Add `--original` to limit inference to the five base scenarios. The audit command above expects a complete single trial. Use `--trials 2` for repeated fixed-seed runs. Add `--ablate` for a fourth mode replacing issue time with receipt time where available in tools only. The raw observations stay intact. This ablation was unit tested and excluded from the measured three-way comparison.

An optional OpenAI-compatible chat-completions provider reads `PRISM_URL` (full endpoint), `PRISM_MODEL` and `PRISM_API_KEY` if `PRISM_GGUF` is unset. Configure only an approved endpoint. It will receive visible fictional prompts, including authorized staff material when that audience is selected. This path uses JSON mode and has not been tested against a service. Keep secrets outside the repository.

## Full local model trial

See the [paired results](reports/RESULTS.md), [traces](reports/full.jsonl), [CSV](reports/full.csv) and [summary](reports/full.json). To regenerate the paired analysis and static viewer from the checked-in traces, run `python -m prism.report` and `python -m prism.export_demo`. Both re-check the trial before producing output.

Version 2 leaves the full competing hypotheses in the inspector. The model sees the highest-ranked recommendation once in schema order, after the requested fields. The same rounding and ranking instructions go to all three modes. Only the PRISM arm gets the computed recommendation. A model can disagree and lose points. The UI highlights differences without correcting a response. Equivalent optimal schedules are accepted.

| Qwen2.5-1.5B strict passes | Direct | Prompted | PRISM |
|---|---:|---:|---:|
| Press | 1/62 | 0/62 | 62/62 |
| Memory | 0/35 | 0/35 | 32/35 |
| Water | 0/33 | 0/33 | 33/33 |
| Cameras | 0/22 | 0/22 | 20/22 |
| GPU | 0/22 | 0/22 | 22/22 |
| All stages | 1/174 | 0/174 | 169/174 |
| Every stage correct in an episode | 0/65 | 0/65 | 62/65 |

**Interpretation.** The model receives a complete candidate decision computed by the tools. This is a test of an assisted system, including whether the model preserves verified fields. The deterministic reference already passes 174/174. The model introduced five errors. No evidence here establishes a benefit from adding an LLM to that reference. Baseline strict scores are particularly sensitive to extra fields. Direct got the action right on 42/62 press stages but was falsely certain on all 45 unresolved ones. Direct and PRISM both passed press seed 1002 stage 5, even though the direct rationale was unhelpful. The strict judge only scores structured fields.

The augmented model selected unsupported memory sources at generated seed 1008 stage 2 and workplace seed 2001 stages 1 and 2. For camera seed 1008, both stages had an action that said stripes even though the explanation placed circle in the north van. All five were counted as failures. The two water episodes with seeds 1002 and 1008 begin with identical visible observations. Both were independently run and recorded. The samples are correlated.

## Failure investigation

**Water.** East intensity went from 5,000/100 = 50 to 6,000/200 = 30 L/m, a 40% decrease. Total litres rose 20%. The old 0.5B response reused +20% for intensity and both available company changes. The engine had calculated −40%, −20% and −5% correctly. The revised inspector shows the underlying litres or rates next to the model's claims.

**GPU.** Before the revision, the 0.5B response chose ABB-CC, whose full groups B and C have weights 2 + 0 = 2. It reported 1 and described a different pair. AAB-BC ties on coverage and full results and wins on shortfalls with A and B at 1 + 2 = 3. After the revision, B can no longer use 3 and 5 together. ABB-CC is then optimal. The new inspector derives the full groups and weights from the actual schedule using only public offers.

| PRISM on three original water and two original GPU stages | Original prompt | Revised prompt |
|---|---:|---:|
| Qwen2.5-0.5B Q4_K_M | [1/5](reports/live.jsonl) | [1/5](reports/recheck.jsonl) |
| Qwen2.5-1.5B Q4_K_M | [5/5](reports/legacy15.jsonl) | [5/5](reports/full.jsonl) |

These five cases favor the larger model. They show no increase in pass count from the prompt revision alone. The exact failure changed on the smaller model. Its revised initial GPU plan assigned C to unavailable slot 3. The original 0.5B run reset the model between calls. Follow-ups used llama.cpp's exact common-prefix cache with complete independent prompts. These are single trials selected for diagnosis, with no independent holdout for this comparison.

Run the five-stage diagnostic with either local model by setting `PRISM_GGUF` and choosing a version.

```bash
python -m prism.benchmark --live --recheck 1 --world evidence --world gpu --out reports/my_v1
python -m prism.benchmark --live --recheck 2 --world evidence --world gpu --out reports/my_v2
```

## Historical 0.5B baseline trial

One local Qwen2.5-0.5B-Instruct Q4_K_M trial per original stage per mode, 36 calls total. Each used temperature 0, seed 42, 4,096 context tokens, 192 maximum completion tokens, the same output grammar, one system instruction and the same stage evidence. Each stage starts fresh. Direct gets the task, schema and observations. Prompted adds a checklist. PRISM adds provenance, constraint checks, candidate hypotheses and the engine's recommendation. No repair calls. Recorded input/output tokens were 4,453/559 direct, 4,633/582 prompted and 9,264/519 PRISM. Added context has a cost. One press call was suspended during CPU contention, so recorded wall times should not be used for speed comparisons.

| Strict stage passes | Direct | Prompted | PRISM |
|---|---:|---:|---:|
| Press | 0/3 | 0/3 | 3/3 |
| Memory | 0/2 | 0/2 | 2/2 |
| Mills | 0/3 | 0/3 | 0/3 |
| Cameras | 1/2 | 1/2 | 2/2 |
| GPU | 0/2 | 0/2 | 1/2 |

Each judge checks structured fields including uncertainty and applicable constraints. Free-text rationale quality is not scored. For example, the direct model sought status initially but failed the trade-off field. All three passed after camera calibration. Only PRISM abstained correctly before calibration. False certainty occurred on 2/3 uncertain stages for each baseline and 0/3 for PRISM. Duplicate risk occurred on 1/3, 3/3 and 0/3 press stages respectively. Both baselines suppressed public facts on 2/2 memory stages, PRISM on 0/2. All modes made arithmetic errors on 3/3 mill stages. PRISM reported +20% East intensity instead of −40%, and chose a lower-fairness schedule before the GPU revision. Error categories overlap.

The separate deterministic reference passed 12/12 original, 126/126 variation and 36/36 transfer checks. Easy, medium and hard counts are 44, 67 and 63 stages, with originals grouped under medium. These checks validate fixture logic. The larger model trial above separately evaluates the generated cases. The 12 original stages are correlated and the model is small. No general performance or statistical claim follows.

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

Next, use pre-registered unseen seeds, replicate with additional models, test ablations and review contradictions between prose and structured decisions. Extend PRISM Challenges beyond two decisions and test how agents handle longer sequences of action-dependent evidence.

## Three-minute demo

- **0:00–0:30** Open Press. Preview navy, try switching, then step past Started to the late Queued notice. Compare issue and arrival times.
- **0:30–1:05** Open Memory. Step to withdrawal, select the caption and toggle Name filter. Switch between researcher and exhibit. Step again to show what the clipping restores.
- **1:05–1:35** Open Water. Compare East total and intensity. Step forward and select Company at each stage to see −20% become −5%.
- **1:35–2:05** Open Cameras. Zoom a still, compare +5 and +7 seconds, then reveal the flash. Explain why one assignment remains.
- **2:05–2:35** Open GPU. Edit slot 2 and replay the starting proposal. Show agreement, advance and repeat. The full-result groups change and fairness goes from 3 to 2.
- **2:35–3:00** Play responses and reveal the verdict. In Benchmarks compare both trial filters. Point out that the deterministic engine alone outperforms the augmented model on the published trial.
