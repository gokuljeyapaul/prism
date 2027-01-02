# Research questions in the code

[Architecture and extension guide](FRAMEWORK.md) · [Research matrix](RESEARCH_MATRIX.md) · [Experimental methods](METHODOLOGY.md) · [Audited findings](FINDINGS.md)

This guide follows a decision from its visible inputs to its score. Paths are relative to the repository root. Historical filenames identify the experiment that produced an artifact. Each study has its own unit of evaluation.

## Shared machinery

| Research question | Implementation | Test or evidence |
|---|---|---|
| What can the agent observe? | [`prism/arena.py`](../../prism/arena.py) uses `Spec`, `Registry.start` and `World.generate` to select named or seeded cases. `World.agent` supplies events through the requested stage to `ReasoningEngine.snapshot`. `World.step` logs the action and advances a fixed sequence. | [`tests/test_arena.py`](../../tests/test_arena.py) checks repeatable resets, unavailable stages and named variants. [`tests/test_benchmark.py`](../../tests/test_benchmark.py) checks the actual prompt prefixes and absence of future calibration. |
| Which evidence still applies? | [`prism/core.py`](../../prism/core.py) stores history in `ReasoningEngine.observe`. `ReasoningEngine.active` filters explicit replacements. `roots` recursively unions parent origins only when every branch resolves. `ReasoningEngine.claims` exposes field-level records. | [`tests/test_slices.py`](../../tests/test_slices.py) covers a lineage cycle and a late obsolete measurement. [`tests/test_memory.py`](../../tests/test_memory.py) checks an unresolved cache parent. |
| How is a recommendation produced? | In `prism/core.py`, `Candidate` holds action, facts, checks, support, reason, rank and uncertainty. `ReasoningEngine.assess` exposes the alternatives supplied by the adapter. `ReasoningEngine.decide` filters and ranks them or delegates to a supplied model. | [`tests/test_audit.py`](../../tests/test_audit.py) compares every main-trial recommendation to the deterministic decision. Candidate support is supplied by the adapter and is not independently proven by the engine. |
| Which information reaches the model? | [`prism/model.py`](../../prism/model.py) builds JSON with `prompt`. Direct receives the common task, observations and requested fields. Prompted adds a checklist. Augmented adds the computed answer. The older prompt also included the assessment. `receipt_only` changes issue times in a tool snapshot while preserving raw observations. | [`tests/test_benchmark.py`](../../tests/test_benchmark.py) shows a resulting reversal on the press backlog. [`tests/test_published.py`](../../tests/test_published.py) reconstructs archived prompt variants. A diagnostic test alone does not establish an effect across the full sample. |
| Where is correctness determined? | [`prism/benchmark.py`](../../prism/benchmark.py) uses `run_stage` for a batch, then `score` and `World.verdict` for each answer. Judges return `gold` and `errors` from the prefix. Empty answers receive an additional error. `World.evaluate` can rescore a played sequence of individual answers. | [`prism/audit.py`](../../prism/audit.py) uses `audit` for matched single-trial model records and `disagreement` for differences excluding reasons. [`prism/report.py`](../../prism/report.py) computes the narrower diagnostic in `action_pass`. |

`Provider.run` in `prism/model.py` requests local schema-constrained JSON or remote JSON-object output, parses the response and applies optional adapter sanitization. The judge determines which fields count toward strict correctness. In particular, separate GPU schedules can tie at the optimal score. The action-only diagnostic ignores ancillary field errors and can miss a forbidden source selection in memory or incorrect water arithmetic. The judge can therefore fail a response whose action matches the recommendation.

**Evidence for the five families.** Filter [model records](../../reports/full.jsonl) and [engine records](../../reports/reference.jsonl) by the world key below, then compare variant, seed, skin, difficulty and stage. The reference prompt field describes the computation for inspection. The reference makes zero model calls. [Additional cases](../../reports/supplement.jsonl) are defined separately by `scenarios` in [`prism/hackorbit.py`](../../prism/hackorbit.py). Keep those counts separate from the [matched trial](../../reports/RESULTS.md).

## Evidence-grounded decision-making

### Conditional authorization and delayed receipts · `press`

- **Input and decision.** In [`prism/press.py`](../../prism/press.py), `_emit` projects a private `_Timeline` into a request, stale index, instruction and subsequent events. `interpret` matches a bounded vocabulary of whole commands. `candidates` uses the latest issued status and compares the latest receipt time with the cutoff. A provisional cancellation acknowledgment leaves execution possible. A confirmed start supports keeping the original. A final release can support switching if authorized and still in time.
- **Judgment.** [`prism/eval_press.py`](../../prism/eval_press.py) uses `gold` to check final receipts, cutoff and separately annotated instruction strings. `errors` distinguishes duplicate risk, tradeoff errors and premature cancellation, among others. The result concerns the justified action given the prefix, even if the hidden outcome is already determined.
- **Boundary and tests.** [`tests/test_press.py`](../../tests/test_press.py) checks identical prefixes, late messages, races and embedded commands. Supplementary stop and renewed-permission cases probe the parser. This is a finite state rule over scripted messages. It neither initiates transactions nor learns a language of authorization.

### Permission to use a claim · `memory`

- **Input and decision.** [`prism/memory.py`](../../prism/memory.py) uses `_case`, `_pdf_case` and `generate` for primary records, derivative chains, requests and policies. `permitted` resolves ancestry and checks the protected-source exception against role, audience and purpose. `candidates` enumerates primary source IDs or none per field, ranking by coverage and then preference. `sanitize` marks disallowed or invalid selections and `_render` constructs output from controlled content.
- **Judgment.** [`prism/eval_memory.py`](../../prism/eval_memory.py) uses `gold` to derive expected selections from document types, request and policy state. `errors` distinguishes blocked selections, unsupported sources and suppression. `consent_diagnostic` in `prism/memory.py` separately compares a name filter with field-level origin checks, including mixed-source derivatives.
- **Boundary and tests.** [`tests/test_memory.py`](../../tests/test_memory.py) covers staff and public use, orphaned derivatives, free text and source preference. [`tests/test_browser.py`](../../tests/test_browser.py) exercises malformed responses. Public observations retain source metadata and omit the protected claim values. The supplemental public interview lists supported fields. The policy does not delete cached records or modify model weights. The judge sees sanitized proposals, so its scores cannot establish the safety of raw model text.

### Dependence, corrections and quantitative scope · `evidence`

- **Input and decision.** [`prism/evidence.py`](../../prism/evidence.py) constructs linked reports and mill readings in `make`. `candidates` counts distinct roots behind the reports, checks the university record's measured field, aggregates litres before computing company change and chooses the widest supported scope. `pct` uses decimal arithmetic and nearest-integer rounding. `explain` exposes operands for comparison with the submitted fields.
- **Judgment.** [`prism/judges.py`](../../prism/judges.py) uses `MillJudge.gold` to prefer the correction by ID and recompute ratios with fractions. `MillJudge.errors` checks typed fields, including null intensity. The judge fixes the origin count and verification status for this fixture family.
- **Boundary and tests.** [`tests/test_slices.py`](../../tests/test_slices.py) covers signed changes, ties to even and reversed delivery. [`tests/test_audit.py`](../../tests/test_audit.py) verifies calculation traces. Source links, measurement units and scope are supplied. The system does not discover copying relationships from prose.

### Temporal reconstruction · `cameras`

- **Input and decision.** [`prism/cameras.py`](../../prism/cameras.py) uses `worlds` to pair each allowed clock offset with each of two route assignments. Both travel times must satisfy the inclusive bounds and any shared flash must agree. `candidates` adds a higher-ranked abstention when there is no unique surviving north identity. A guess from the volunteer cannot eliminate a feasible route. However, `generate` always sets the guess opposite the actual north identity. The prompt exposes that guess. Reversing it agrees with all 15 determinate matched stages (14 generated and one base), leaving the seven abstentions unresolved.
- **Judgment.** `CameraJudge.gold` in `prism/judges.py` intersects admissible offset sets for each route and checks whether recall is warranted. `CameraJudge.errors` separates unjustified elimination from wrong identity. Impossible inputs raise an exception in the judge even though the adapter can abstain.
- **Boundary and tests.** [`tests/test_slices.py`](../../tests/test_slices.py) checks ambiguity, unique identity across multiple offsets and clock arithmetic. [`tests/test_published.py`](../../tests/test_published.py) checks the visual inspector against the judge. Models receive text with timestamps, never pixels. The calibration stage is scripted.

### Scheduling and commitment revision · `gpu`

- **Input and decision.** [`prism/gpu.py`](../../prism/gpu.py) uses `_Role.offer` to publish usable slots, full pairs and shortfalls without local notes. A revised offer replaces an old bid. `_extend` assembles compatible bids. `candidates` keeps one representative per score and returns up to three ranks ordered by coverage, full results and summed shortfalls for full groups.
- **Judgment.** [`prism/eval_gpu.py`](../../prism/eval_gpu.py) enumerates schedules with `gold` and independently scores held slots in `_score`. `errors` checks constraints, score fields, optimality and a short list of private phrases. A tied optimum may differ from the representative.
- **Boundary and tests.** `negotiate` and `_Delegate.reply` in `prism/gpu.py` simulate voting on a proposal and a possible counteroffer for inspection. These messages do not enter the model benchmark. [`tests/test_gpu.py`](../../tests/test_gpu.py) compares bids with the exhaustive judge and tests revised commitments. Shortfalls define one chosen fairness objective. Neither strategic negotiation by language models nor semantic privacy is established.

## Planning, consistency and tool selection

### Sequential planning under uncertainty

1. **Construct and reveal.** [`prism/branch.py`](../../prism/branch.py) uses `draw` to generate a `Trial`. `BranchWorld.agent` exposes offers with a correction and a copy, possible shocks and legal moves. `BranchWorld.step` commits to a start, applies the hidden realization and later applies the follow-up. `BranchWorld.menu` enforces start-specific locks in tuning.
2. **Compare policies.** [`prism/branch_run.py`](../../prism/branch_run.py) uses `run_pair` to maintain separate worlds on the same trial. `ledger` reconciles records and `partial` supplies only start-plus-shock balances to the aided model. `Greedy.candidates` scores the immediate worst case. [`prism/branch_controls.py`](../../prism/branch_controls.py) uses `Lookahead.candidates` to maximize over legal moves separately for each shock, then take the worse score. Both controls use programmed utilities.
3. **Score and audit.** [`prism/branch_judge.py`](../../prism/branch_judge.py) builds a payoff `table`, enumerates contingent `guarantees` and uses `evaluate` to separate initial regret from realized follow-up loss. Success requires both to be zero. `heldout` selects instances with a unique best start and disjoint optimal follow-ups there. [`prism/branch_report.py`](../../prism/branch_report.py) uses `audit` to replay actions and `controls` to check simulated scores.

[Recorded actions and protocol](../../reports/branch/README.md) · [Branch isolation and counterfactual tests](../../tests/test_branch.py) · [Registry integration](../../tests/test_branch_registry.py) · [Replay tests](../../tests/test_branch_artifacts.py)

A choice changes the second prompt. Matching the initial scenario does not imply identical later inputs. The two-turn experiment tests recovery on the realized branch, leaving the other follow-up unobserved.

### Contingent policy reasoning

1. **Specify mechanics.** [`prism/v2_world.py`](../../prism/v2_world.py) exposes both shocks in `Episode.view` and realizes one in `World.step`. [`prism/v2_transit.py`](../../prism/v2_transit.py) models one-way berth substitution. [`prism/v2_festival.py`](../../prism/v2_festival.py) clips losses before adding crew output and scores bundles. Each defines `draw`, `after`, `finish`, `utility` and a separately coded `judge`.
2. **Propose and select.** [`prism/v2_policy.py`](../../prism/v2_policy.py) uses `run` to request one plan or three plans plus a preferred start. `tool` provides all post-shock balances or all final pairs for one start. A shared selector chooses the adaptive aid. Identical fixed and adaptive wide requests reuse one response. [`prism/v2_run.py`](../../prism/v2_run.py) uses `tokens` to reserve 96 input tokens for sham or aided calls and `episode` to execute the model pick and checker choice. Direct calls omit that slot.
3. **Verify and score.** In `prism/v2_world.py`, `verify` computes the two scores for a submitted policy. `choose` maximizes the lower score, then the sum, retaining the earlier proposal on ties. [`prism/v2_judge.py`](../../prism/v2_judge.py) uses `matrix`, `maxima` and `grade` to check the best guaranteed start and both branch-specific responses. Realized success requires only the correct start and the observed branch. [`prism/v2_report.py`](../../prism/v2_report.py) compares the bounded checker with controls including search over all 27 plans in `controls`.

[Calls and protocol](../../reports/branch-v2/README.md) · [All-branch and tool tests](../../tests/test_v2.py) · [Ferry](../../tests/test_v2_transit.py) · [Festival](../../tests/test_v2_festival.py) · [Replay](../../tests/test_v2_artifacts.py)

The checker cannot improve a single candidate or assemble a new policy from parts. A correct realized trajectory may conceal a suboptimal response to the other shock.

### Decision consistency and presentation bias

[`prism/v3_run.py`](../../prism/v3_run.py) uses `cases` for a fresh sample, then `trial` generates three plans once per episode. `choice_input` uses numeric start IDs. `layouts` crosses three label rotations with three order rotations. Each ballot is decoded to a physical plan before comparison. The original generation includes a preference in a different response format.

[`prism/v3_report.py`](../../prism/v3_report.py) uses `switches` to count groups with more than one physical choice while holding one axis fixed. `summarize` computes stability, plurality with unresolved ties, bounded checking and exhaustive selection. `aggregate` separates ballot totals from episode passes. The nine layouts per episode are repeated measurements and sample only part of the permutation space.

[Ballots and protocol](../../reports/challenges-v3/README.md) · [Rotation coverage, synthetic biases and replay](../../tests/test_v3.py)

### Adaptive tool selection across tasks · 14B

[`prism/transfer_run.py`](../../prism/transfer_run.py) uses `samples` to retain six-option cases with three to five feasible options and one best net gain. It compares each calculator's `value` with an alternative `judge` before accepting a case. [`prism/transfer_one.py`](../../prism/transfer_one.py) checks garden clearance and geometry with strips, [`prism/transfer_two.py`](../../prism/transfer_two.py) checks beacon overlap with sets and [`prism/transfer_three.py`](../../prism/transfer_three.py) checks rune production with repeated subtraction.

[`prism/transfer.py`](../../prism/transfer.py) uses `solve` to run one selector, one unaided proposal and all three aid pairs. The harness has the seed and full value table. The model receives a question under a constrained grammar. `tools` prints two columns from feasibility, gain and cost. `check` uses all three quantities to select the highest net feasible member of the proposed pair, returning no choice when neither is feasible.

[`prism/transfer_report.py`](../../prism/transfer_report.py) uses `results` to reuse the selected fixed response for the adaptive score, `compare` for paired discordances and `report` for the across-domain criterion. The hindsight comparison asks whether **any** aided pair contained the winner. It cannot be deployed as a routing rule. This study has separate task mechanics and a different model size from the contingent experiments.

[Calls and protocol](../../reports/transfer/README.md) · [Calculator, prompt boundary and replay tests](../../tests/test_transfer.py)

## From traces to the public interface

| Surface | Source and boundary | Check |
|---|---|---|
| Local Arena | [`prism/app.py`](../../prism/app.py) uses `execute` and `verdict` to separate running a stage from inspecting its evaluation. `replay` in `prism/benchmark.py` looks up recorded prompts. | [Stage gating and replay](../../tests/test_benchmark.py) |
| Recorded viewer | [`prism/export_demo.py`](../../prism/export_demo.py) uses `export` to audit logs and append reference judgments, explanations and `public_view` from [`prism/inspector.py`](../../prism/inspector.py). [`docs/viewer.js`](../../docs/viewer.js) reads the exported episodes. | [Static export parity](../../tests/test_published.py) |
| Browser calculations | [`docs/research.js`](../../docs/research.js) configures scenarios. [`docs/runtime.js`](../../docs/runtime.js) calls [`docs/python-worker.js`](../../docs/python-worker.js) and [`prism/browser.py`](../../prism/browser.py) for generation, prompt preparation and scoring. `dispatch` routes requests and `_parse` validates submitted JSON. The optional [inference worker](../../docs/inference-worker.js) resets chat between modes. | [Prompt, schema and bundle parity](../../tests/test_browser.py) · [Research Lab smoke test](../../tests/research_smoke.py) |
| Planning explorers | `render` in [`prism/branch_site.py`](../../prism/branch_site.py), [`prism/v2_site.py`](../../prism/v2_site.py) and `prism/v3_report.py` supplies data to [sequential](../../docs/branch.js), [contingent](../../docs/plans.js) and [presentation](../../docs/challenges.js) views. The browser can expose counterfactuals for human inspection. | [Sequential](../../tests/branch_smoke.py) · [Contingent](../../tests/v2_smoke.py) · [Presentation](../../tests/v3_smoke.py) |

The [research overview](index.html) is a separate static build. In [`prism/publication.py`](../../prism/publication.py), `outcomes` reads the saved summaries, `references` extracts bibliography entries and `build` inserts both into [the template](../../tools/research.html). The command `python -m prism.publication --check` checks page consistency with those inputs. Recompute results independently before relying on that consistency check.

Reconstruction checks saved answers against regenerated inputs, transitions and scores. It does not independently reproduce model sampling. Where token receipts are supported, recomputing their digests also requires the corresponding tokenizer. See [methods](METHODOLOGY.md) for the distinction between audit and inference.
