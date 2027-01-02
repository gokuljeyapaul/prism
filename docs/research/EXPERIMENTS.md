# Experiments and evidence index

[Methodology and reproduction](METHODOLOGY.md) · [Findings](FINDINGS.md) · [Limitations](LIMITATIONS.md)

These studies vary **who supplies the candidate decision** and **who selects it**. A stage, a two-turn trajectory, a complete contingent policy and a ranking ballot answer different questions. Each study has its own denominator. Directory names below identify historical records.

## Evidence-grounded decision-making

**Can a model preserve a complete recommendation when the decision requires multiple linked fields?** In the [matched study](../../reports/RESULTS.md), each mode sees the same fixed observation history at each stage. The model either works directly from that history, receives a general checklist, or receives a complete decision from a specialized engine. A fourth, deterministic comparison submits that decision directly. Later stages arrive even after a bad decision.

| Family | Decision and failure being tested | Stages per mode |
|---|---|---:|
| Print shop | Act on conditional authority amid delayed acknowledgements and stale status. Premature cancellation and false certainty are separate errors. | 62 |
| Consent | Select permitted, supporting sources for individual fields after withdrawal or new evidence. All 35 targets require an answer. | 35 |
| Water evidence | Choose publication scope, reconcile copied and corrected reports and distinguish total litres from litres per metre. | 33 |
| Camera chronology | Decide identity, recall and uncertainty as clock offsets constrain feasible routes. Inputs describe events in text. | 22 |
| GPU allocation | Revise a six-slot schedule subject to fixed commitments and outages. Optimize coverage, then full allocations, then the shortfall tie-break. | 22 |

The [scenario generator](../../prism/arena.py) supplies five originals, 50 variations and ten narrative transfers. The resulting 65 episodes contain 12, 126 and 36 stages respectively by split. Each of three 1.5B model conditions contributes one response per stage, totaling 522 calls. The reference uses zero calls.

| Record | Stage traces | Table | Grouped metrics |
|---|---|---|---|
| Matched trial | [JSONL](../../reports/full.jsonl) | [CSV](../../reports/full.csv) | [JSON](../../reports/full.json) |
| Engine | [JSONL](../../reports/reference.jsonl) | [CSV](../../reports/reference.csv) | [JSON](../../reports/reference.json) |
| Original 0.5B trial | [JSONL](../../reports/live.jsonl) | [CSV](../../reports/live.csv) | [JSON](../../reports/live.json) |
| 0.5B revised prompt diagnostic | [JSONL](../../reports/recheck.jsonl) | [CSV](../../reports/recheck.csv) | [JSON](../../reports/recheck.json) |
| 1.5B original prompt diagnostic | [JSONL](../../reports/legacy15.jsonl) | [CSV](../../reports/legacy15.csv) | [JSON](../../reports/legacy15.json) |
| Supplement | [JSONL](../../reports/supplement.jsonl) | [CSV](../../reports/supplement.csv) | [JSON](../../reports/supplement.json) |

**Did a prompt change fix earlier failures?** The 36-call 0.5B experiment covers only the 12 original stages. The diagnostic crosses two prompts with two checkpoint sizes on the same three water and two GPU stages, augmented mode only. Two cells reuse the original subset of the 0.5B and full 1.5B runs. The other two logs contain five calls each. The cases were selected after inspecting failures.

**Do the patterns persist in targeted scenarios?** The [supplement](../../reports/HACKORBIT.md) adds seven print timelines, three consent roles and one narrowed camera offset. These 11 episodes contain 20, nine and one stages by family, giving 90 calls at 1.5B. A [separate withdrawal test](../../tests/test_published.py) compares a name filter with field-level provenance. The water ledger and GPU delegate exercises reuse existing observations and add no model trials.

## Sequential planning under uncertainty

**Can an agent make an irreversible commitment and recover after a shock?** Three offers include a correction. The model commits to one before learning which coordinate is reduced, then chooses a legal adjustment on the surviving state. The mural objective maximizes area. The console objective minimizes absolute deviation from a target and locks a control based on the start. Development used a different objective on kits.

The sampler takes 12 qualifying cases per task with a unique robust start and disjoint optimal replies at that start. Direct and assisted policies share the shock. Assistance supplies corrected balances, leaving move evaluation to the model. Two checkpoints × two conditions × two turns × 24 episodes give 192 calls. Compare exact uniform play, immediate worst-case scoring and lookahead with optimal recovery. The lookahead control was specified before sampling and implemented after the freeze.

[Protocol](../../reports/branch/PROTOCOL.md) · [Method](../../reports/branch/METHOD.md) · [Report](../../reports/branch/README.md) · [1.5B](../../reports/branch/small.jsonl) · [7B](../../reports/branch/large.jsonl) · [Scores](../../reports/branch/results.json)

## Contingent policy reasoning

**Can proposal generation, tool selection or verification improve a plan for both possible shocks?** The model commits to an entire policy before the reveal. Ferry dispatch allows one-way substitution of spare capacity. Festival production clips negative inventory and rewards complete bundles. Separate AI authors supplied rules and payoff implementations under a common interface. Each domain contributes 12 fresh cases balanced between shocks. At the unique best start, each shock has a unique best response and repeating one move strictly lowers the guarantee.

Compare one proposal against one per start plus a preferred start. Vary the input among raw evidence, whitespace, a fixed ledger and model-selected calculations. The checker sees exactly the three proposals from a wide response. The primary comparison pits the 7B direct model’s own wide choice against adaptive tooling plus checking. Rechecking the direct proposals separately isolates selection on a fixed candidate set.

[Protocol](../../reports/branch-v2/PROTOCOL.md) · [Method](../../reports/branch-v2/METHOD.md) · [Report](../../reports/branch-v2/README.md) · [1.5B](../../reports/branch-v2/small.jsonl) · [7B](../../reports/branch-v2/large.jsonl) · [Scores](../../reports/branch-v2/results.json)

## Decision consistency and presentation bias

**Does the same physical plan win after relabeling or reordering?** On six fresh ferry and six fresh festival cases, each domain evenly split between shocks, the 7B model generates one set of three policies per case. Numeric start identifiers separate physical commitments from option letters during re-ranking. Crossing three cyclic labelings with three cyclic row orders places every proposal in every letter–row combination once. Seeded permutations determine the starting layouts and presentation sequence. The 12 generation calls and 108 ballots measure behavior on 12 cases.

Compare the original choice, plurality across layouts, symbolic selection from those three policies and search over all policies. Only re-ranking varies the layout. Generation keeps the original format.

[Protocol](../../reports/challenges-v3/PROTOCOL.md) · [Report and reproduction](../../reports/challenges-v3/README.md) · [Prompts and ballots](../../reports/challenges-v3/run.jsonl) · [Scores](../../reports/challenges-v3/results.json)

## Adaptive tool selection across new tasks

**Can a router choose useful calculations across domains?** In a separate 14B pilot, three AI-authored tasks share a six-option interface. Garden geometry, beacon coverage and rune arithmetic each contribute six cases with three to five feasible options and a unique feasible winner. The first freeze specified the router and comparisons. The second fixed the adapters, sampling and runner after clarifying column labels and invalid-response handling.

The model chooses two aids from feasibility, gain and cost before seeing their outputs. Each case includes this router call, a direct proposal call and all three fixed aid-pair calls. Each proposal contains two distinct options in preference order. The adaptive condition reuses the selected fixed response. These 90 calls support paired comparisons with direct choice, checked direct and checked feasibility plus gain. This pilot changes the model, tasks and action format together. Its name in the archive is separate from the narrative transfer split in the matched trial.

[Protocol](../../reports/transfer/PROTOCOL.md) · [Report and reproduction](../../reports/transfer/README.md) · [Prompts and selections](../../reports/transfer/run.jsonl) · [Scores](../../reports/transfer/results.json)
