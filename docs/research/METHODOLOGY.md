# Methodology and reproduction

[Experiment index and raw records](EXPERIMENTS.md) · [Findings](FINDINGS.md) · [Limits on inference](LIMITATIONS.md)

## What reaches the model

A **case** specifies public mechanics and observations. A **judge** computes a target or acceptable set. A **checker** ranks candidates from public rules and available evidence. An evaluation log may contain all three. The model receives only the constructed input, including any assigned assistance.

In the [snapshot arena](../../prism/arena.py), the current history ends at the visible stage. [ReasoningEngine.snapshot](../../prism/core.py) deep-copies that history and removes stage lists from the case. The [benchmark runner](../../prism/benchmark.py) collects the modes before grading and advances through a fixed script. [Prompt construction](../../prism/model.py) includes the task, audience, purpose, visible events and required JSON. Direct is already a structured task. Prompted adds a generic checklist. The augmented condition supplies the engine decision, which can contain every scored field. This creates a strong informational advantage despite matched observations and decoding.

In the earlier prompt the augmented input includes assessment and recommendation together. The revised prompt adds applicable guidance across conditions, puts the schema before the tool block and includes only the recommendation in schema order plus review instructions. The model may change fields. On invalid JSON, the provider first returns an empty mapping from the parsing step. Before grading, [consent sanitization](../../prism/memory.py) marks disallowed, missing and invalid selections and renders prose from permitted selections in every mode. This turns even an empty mapping into a populated response with error markers. Both forms fail, so counting empty logged objects cannot recover the number of parse failures. These logs preserve scored objects, so they cannot reconstruct arbitrary original prose.

The [sequential runner](../../prism/branch_run.py) supplies a fresh snapshot and legal alphabet each turn. Retained events can change display order. Explicit replacement links identify corrections. The first choice determines which evidence and controls survive. Both shocks are initially described, while the realized shock appears only after commitment. In [contingent planning](../../prism/v2_run.py) the model commits to both replies before the simulator reveals a shock and executes the corresponding reply. The [re-ranking runner](../../prism/v3_run.py) collects ballots without executing a trajectory. The [ranking report](../../prism/v3_report.py) later calls [grade](../../prism/v2_judge.py) to evaluate plans against both shocks. No judge verdict or previous ranking enters a ballot. In the [routing pilot](../../prism/transfer_run.py), sampling computes the independent answer in advance. The [solver](../../prism/transfer.py) receives evidence, public calculations and a seed for ordering tools. The serialized question omits the seed, key and checker verdict.

## Models and budgets

The local experiments use Qwen2.5 Instruct GGUF Q4_K_M, greedy decoding at temperature 0 and model seed 42. The reproduction environment pins llama-cpp-python 0.3.16 in [pyproject.toml](../../pyproject.toml). Local settings use four threads and 4,096 context tokens except for the 1,024-token routing pilot. Contingent planning, re-ranking and routing explicitly set repeat penalty to 1. A completion cap includes room for termination.

| Study | Checkpoints | Output constraint and maximum tokens per call |
|---|---|---|
| Snapshot studies | 0.5B historical, 1.5B matched and supplement | JSON schema, 192 |
| Sequential | 1.5B, 7B | One legal letter per turn, 3 |
| Contingent | 1.5B, 7B | Tool choice 3, single policy 5, three policies plus choice 15 |
| Consistency | 7B | Three policies plus choice 15, each ballot 3 |
| Routing | 14B | Aid pair or two distinct option letters, 4 |

Equal decoding settings do not ensure equal computation. Across the matched trial the direct, prompted and augmented modes consumed 66,611, 69,395 and 80,065 input tokens respectively. The earlier 0.5B run reset between calls. Later runs can reuse exact prefixes while supplying each complete prompt. Timings include machine and cache effects.

In [contingent generation](../../prism/v2_policy.py) the fixed ledger gives six post-shock balances. The adaptive selector chooses that ledger or all six final pairs for a single start, without utility scores. Each aided planning request reserves 96 tokens for the aid and pads unused positions with the space token. The whitespace control fills the entire slot. The direct condition has no slot. Length matching holds within budget for the slot conditions only. One selector call serves both budgets. A ledger selection reuses the fixed wide completion. Thus 24 × 8 potential calls per checkpoint become 179 and 187 actual calls after 13 and five reuses. The two budgets also change instructions and grammar.

## Scoring and controls

### Structured decisions

A strict pass requires no judge errors. The [print](../../prism/eval_press.py), [consent](../../prism/eval_memory.py), [water and camera](../../prism/judges.py) and [scheduling](../../prism/eval_gpu.py) checks cover different fields. An episode passes strictly only when every stage passes. Diagnostic errors may overlap. False certainty counts an explicit false uncertainty flag when uncertainty was required. Explanatory quality is ungraded, although the scheduler checks for specific private phrases.

The [action diagnostic](../../prism/report.py) compares action labels except in scheduling, where tied optimal schedules count and ancillary reporting, uncertainty and private-phrase errors are ignored. This metric checks only release versus abstention for memory and publication scope for water. A high action score need not imply correct evidence or safe content.

### Planning and selection

Let U(a,s,m) be terminal utility for start a, shock s and legal reply m. The guarantee with optimal recovery is **G(a) = min over s of max over legal m of U(a,s,m)**. A robust start maximizes G. No probabilities over shocks are fitted.

- The [sequential judge](../../prism/branch_judge.py) awards a planning pass for a robust start and a finish pass for any tied best move in the reached state. Success requires both. Greedy maximizes the immediate worst score before considering recovery. Lookahead optimizes G. Uniform play averages over legal actions at each turn.
- The [contingent judge](../../prism/v2_judge.py) requires the robust start and optimal replies under **both** shocks. Realized success requires the robust start and the correct realized reply only. Guarantee regret subtracts the submitted policy’s worse payoff from the best G. Keep payoffs and regret in domain units. The [checker](../../prism/v2_world.py) maximizes the lesser payoff, then their sum, then prefers the earlier proposal. With these unique optima, a winning policy always beats the alternatives if present. Full search considers 3 × 3 × 3 = 27 policies. The random checked control enumerates all 9³ triples with one response pair per start.
- The [ranking analysis](../../prism/v3_report.py) decodes option letters into physical policies. Stability requires one plan across all nine layouts. A switch means at least two distinct picks among three ballots with one axis fixed. Plurality ties abstain and fail. A checker uses the original proposal order.
- In the [routing analysis](../../prism/transfer_report.py), a pass selects the unique feasible maximum of gain minus cost. The checker filters proposed options for feasibility and preserves proposal order in score ties. No feasible proposal means abstention and failure. Invalid pairs fail. Hindsight credits any successful fixed aid pair per case. The uniform expectation averages all 15 unordered pairs of distinct options. Exhaustive search checks all six.

## Sampling and comparisons

The snapshot studies use authored cases. Later studies derive sampling randomness from the first 15 hexadecimal digits of the recorded freeze commit. The [experiment index](EXPERIMENTS.md) links each protocol and eligibility rule. These rules condition on problem structure before inference. The samples do not estimate frequencies in an unrestricted population.

Compare methods on the same case. Count both pass, reference only, alternative only and neither. For b and c discordant counts, the exact two-sided sign test doubles the lower tail through min(b,c) of a Binomial(b+c, 0.5), capped at one. The test assumes exchangeable win directions under the null and independent pairs. Shared generators and few discordances limit interpretation. Sequential contrasts are exploratory. The contingent protocol specifies one primary contrast. The routing protocol requires higher adaptive scores overall and within each domain against all three comparators, and tests the three overall contrasts at 0.05/3 each. The across-domain criterion and the significance threshold are distinct. No ballot-level independence or pooled test is assumed.

## Reproduce from saved responses

Use a shell at the repository root with Python 3.12. After dependency setup these checks require no weights, credentials or live calls. They compare regenerated reports in a temporary directory and leave the archived records untouched.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
pytest -q
python -m prism.audit reports/full.jsonl
python -m prism.hackorbit
out=$(mktemp -d)
python -m prism.branch_report > "$out/sequential.json"
diff -u reports/branch/results.json "$out/sequential.json"
python -m prism.v2_report > "$out/contingent.json"
diff -u reports/branch-v2/results.json "$out/contingent.json"
python -m prism.v3_report > "$out/ranking.json"
diff -u reports/challenges-v3/results.json "$out/ranking.json"
python -m prism.transfer_report > "$out/routing.json"
diff -u reports/transfer/results.json "$out/routing.json"
```

Each diff should be empty. To recheck historical prompts, print both scoring measures and compare deterministic decisions, run the following in the same environment. The archived reference records the earlier prompt for inspection despite making zero calls. Current reference runs serialize the revised prompt. Compare decisions and verdicts independently of prompt formatting and timing.

```bash
python - <<'PY'
from prism.arena import dataset
from prism.audit import audit
from prism.benchmark import MODES, REPORTS, read, run
from prism.hackorbit import scenarios
from prism.report import action_pass, report

base = [s for s in dataset() if s.split == "original"]
subset = [s for s in base if s.world in ("evidence", "gpu")]
for name, specs, modes, version in [
    ("live", base, MODES, 1),
    ("legacy15", subset, ("prism",), 1),
    ("recheck", subset, ("prism",), 2),
    ("full", dataset(), MODES, 2),
    ("supplement", scenarios(), MODES, 2),
]:
    rows = read(REPORTS / f"{name}.jsonl")
    audit(rows, specs, modes, version)
    if name == "full":
        assert report(rows) == (REPORTS / "RESULTS.md").read_text()
    for mode in modes:
        group = [r for r in rows if r["mode"] == mode]
        print(name, mode, sum(r["passed"] for r in group),
              sum(map(action_pass, group)), len(group))

saved = read(REPORTS / "reference.jsonl")
for old, new in zip(saved, run(dataset()), strict=True):
    assert all(old[k] == new[k] for k in old if k not in ("prompt", "seconds"))
assert len(saved) == 174 and all(r["passed"] for r in saved)
extra = list(run(scenarios()))
assert len(extra) == 30 and all(r["passed"] for r in extra)
PY
```

### Optional local inference

For fresh outputs install the local extra with a C++ toolchain, acquire the specified GGUF files and use a new temporary directory per run. The [sequential setup](../../reports/branch/METHOD.md#reproduce) and [model pins](../../prism/branch_run.py) identify the 1.5B file and both 7B shards. With the verified 1.5B file in place, the matched trial and supplement can be repeated as follows.

```bash
export PRISM_GGUF="$PWD/.models/qwen2.5-1.5b-instruct-q4_k_m.gguf"
echo "6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e  $PRISM_GGUF" | sha256sum -c - || exit 1
out=$(mktemp -d)
python -m prism.benchmark --live --out "$out/full"
python -m prism.audit "$out/full.jsonl"
python -m prism.hackorbit --local --out "$out/supplement"
python -m prism.benchmark --live --recheck 1 --world evidence --world gpu --out "$out/old"
python -m prism.benchmark --live --recheck 2 --world evidence --world gpu --out "$out/new"
```

The [contingent](../../reports/branch-v2/METHOD.md), [ranking](../../reports/challenges-v3/README.md) and [routing](../../reports/transfer/README.md) instructions include the original sampling arguments, weight requirements and optional vocabulary checks. Use their temporary output commands and omit site-writing commands when auditing. A model-free replay validates consistency of saved questions, actions and scores. A vocabulary audit additionally checks encoded inputs against pinned files. Neither authenticates the originating inference process. Hardware, runtime builds and prompt versions can change greedy completions. Browser runs are separate demonstrations.
