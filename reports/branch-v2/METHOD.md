# Reproduce the PRISM Challenges v2 study

[Read the pre-sampling protocol](PROTOCOL.md) · [Frozen source](https://github.com/gokuljeyapaul/prism/tree/c7fe76255362527a41fec983ca5be35911b86175) · [Explore in Benchmarks](https://gokuljeyapaul.github.io/prism/)

## What changed from PRISM Challenges v1?

The earlier track asked the model to act again after a shock. V2 asks it to **commit to a complete contingent policy**. In `AYZ`, A is the initial choice, Y is the response to P and Z is the response to Q. The simulator applies the start and executes the move for the actual shock. The independent judge checks both possible responses, including the one never executed. A planning failure cannot be erased by a lucky draw. Do not pool this metric with v1 or the original five simulations.

Two separate AI agents developed the ferry and festival domains under the same public pair interface. Each was asked to work independently without reading model policies, earlier experiments or the other domain. They wrote their own mechanics and a separate payoff implementation. The ferry simulator tracks shortages and substitution while its judge counts boarded passengers. The broadcast simulator uses integer division to count bundles while its judge removes bundles in a loop. The integration agent knew the task families and could see their rules. This is a held-out draw from independently implemented generators, not human-authored blind validation.

In each trial three starting offers, two possible shocks, three moves and a stale offer are visible. An explicit replacement link allows PRISM's shared evidence engine to exclude the old offer. The response cannot contain arbitrary prose. A legal grammar expresses the available choices alone. No call receives any judged score, recommended action, hidden shock realization or feedback from another policy. After the selector picks a tool, only the selected computation is appended to the public evidence.

| Model choice | Partial information supplied |
|---|---|
| L | Six states, one for every start and shock before taking a final move |
| A, B or C | Six hypothetical final pairs for that start across both shocks and all moves. The model still has to apply the objective and compare starts |

## Comparisons

- **Search breadth.** Short generates one contingent plan. Wide generates a candidate per start plus the model's preferred start. The same checkpoint, temperature, seed and evidence are used. Prompt wording, output format and candidate count change together. The test measures this structured planning budget. It does not measure hidden reasoning or free-form deliberation.
- **Length.** Direct has no slot. Sham has a slot of 96 individual space token IDs. Fixed and adaptive occupy the same 96 positions with tool output followed by space tokens. The request prefix and suffix are separately tokenized using the checkpoint vocabulary. Equal counts apply to the planning prompt within an episode and budget. Whitespace padding can itself influence behavior. Completion lengths and the separate tool-selection cost are reported independently. No intervention perfectly isolates semantic content.
- **Adaptive selection.** Compare adaptive wide to fixed wide. Both use the same proposal and ranking grammar. The fixed tool is always L. When the model requests L, we reuse the identical wide completion and log the source. One selector call is shared across the two adaptive budgets. These paired results are not independent replications. A choice distribution alone cannot establish that the choice was appropriate.
- **Verification.** For each wide request, compare the model’s own pick with the symbolic pick from exactly the same proposals. The verifier evaluates both shocks from visible rules. It selects the highest worst score, breaking ties by the highest sum, then earlier proposal. A true full pass, if proposed, always wins here because the robust start is unique and there is only one proposal per start. The verifier can reject a poor pick but cannot recover a missing plan. This structural advantage is intentional.
- **Proposal quality.** Enumerate every combination of one random plan per start under that same checker. The resulting exact expectation separates proposal quality from the benefit of checking. With one winning policy among 27, plain uniform play succeeds with probability 1/27. Uniform proposals per start with verification succeed with probability 1/9. Full symbolic enumeration considers all 27 plans with access to the complete public mechanics. This is a task-specific ceiling.
- **Uncertainty.** Count paired passes and failures on the same 24 episodes. Two-sided exact sign tests use only discordant pairs. The primary contrast was specified before sampling. All other tests are exploratory without multiplicity adjustment. Small samples, common task rules and balanced shocks limit generalization. No change of checkpoint identifies an internal cognitive process.

## Inspect a row

The trial nonce is the first 15 hex digits of the freeze commit, interpreted as an integer. Each JSONL line identifies the model, episode seed, split, difficulty, domain and configuration. `calls` records public input fields, input-token SHA-256 digest, counts and completion. `arms` includes the call source, proposed policies, model pick, checked pick, and execution of each. One-plan arms have no meaningful reranking. The verifier is run only after generation. Scores in these logs are never fed back as tool text. For each proposal, `arms` stores the verifier’s score pair in `scores`, ordered P then Q.

For each selected policy, [results.json](results.json) records the independent judge’s score for the realized shock (`points`). The two `recourse` flags indicate whether the response to each shock is optimal for that start. The judge computes `regret` by subtracting the policy’s worse score across P and Q from the best achievable guaranteed score. Raw scores differ in units between tasks.

## Audit without inference

From the repository root use Python 3.11 or 3.12. The standard audit needs no weights or external service.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
pytest -q
python -m prism.v2_report > /tmp/branch-v2.json
diff -u reports/branch-v2/results.json /tmp/branch-v2.json
python -m prism.v2_site
git diff --exit-code -- docs/plans-data.js
python -m http.server 8000 --bind 127.0.0.1 --directory docs
```

Open http://127.0.0.1:8000/ and choose **Benchmarks → PRISM Challenges v2**. To exercise the browser from another terminal in the same virtual environment, install Playwright and Chromium if needed, then run this command.

```bash
python -m pip install playwright
python -m playwright install chromium
PRISM_DEMO_URL=http://127.0.0.1:8000/ python tests/v2_smoke.py
```

## Audit tokens or repeat local inference

Use a C++ toolchain and the two official Qwen2.5 Instruct Q4_K_M checkpoints. Download commands and the paths under `.models` are shared with [the v1 setup](../branch/METHOD.md#reproduce). V2 validates each file against the pinned SHA-256 hashes in `prism/branch_run.py`. Do not run the v1 inference commands for this study.

```bash
python -m pip install -e '.[local]'
python -m prism.v2_report --models .models > /tmp/branch-v2-checked.json
diff -u reports/branch-v2/results.json /tmp/branch-v2-checked.json
out=$(mktemp -d)
python -m prism.v2_run 1.5B 900692860019811623 "$out/small.jsonl"
python -m prism.v2_run 7B 900692860019811623 "$out/large.jsonl"
python -m prism.v2_report --folder "$out" --models .models > "$out/results.json"
```

The optional token audit retokenizes all requests and checks the stored receipts. It does not authenticate an arbitrary log’s producer. Fresh generation can vary across builds and hardware. Reusing these published cases now measures replication. A new confirmatory study needs a new frozen draw. To extend the suite, register a module exposing TITLE, RULES, draw, after, finish, utility and judge with `v2_world.register` and define a new protocol cohort. The original domain list remains frozen.
