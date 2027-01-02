# Research foundations

A cancellation acknowledgment arrives just before a deadline. What does it establish? The shop received a request. The first order might still run. Even a definitive cancellation would leave a separate question about permission to place another order.

PRISM studies whether keeping these distinctions explicit helps an agent decide. The same approach raises a measurement problem. If a rule already determines the action and the model sees that answer, a correct response tells us little about the model's ability to derive it. The experiments vary what the tools supply, who proposes actions and who chooses among them.

This is a focused narrative review. Numbers refer to the [annotated bibliography](REFERENCES.md). The studies below motivate questions and comparison methods. PRISM results come from the linked experiment records. See the [implementation map](IMPLEMENTATION_MAP.md) for tests and the [research matrix](RESEARCH_MATRIX.md) for the evidence behind each proposed contribution.

## What can an agent know before it acts?

### Possible worlds and belief states

In one standard semantics of epistemic logic [9], an agent knows a proposition at a world if it holds in every world the agent considers possible there. A useful distinction follows. Both the proposition and its negation can remain possible. Failure to confirm execution gives no proof of cancellation. A conclusion can also be robust to some unresolved details, as when every feasible clock offset implies the same identity.

A partially observable Markov decision process (POMDP) [1] gives uncertainty a quantitative role. A belief state assigns probabilities to hidden states. Actions and observations update that distribution. A policy can trade off immediate reward against the value of a better-informed later choice. A question costs time, so it may be worth asking only if the answer can still affect what happens.

[The core](../../prism/core.py) stores an event history. `ReasoningEngine.active` removes explicitly superseded IDs and orders the remaining records by issue time. New evidence triggers a fresh assessment when queried. In deterministic mode, `decide` filters candidates by Boolean checks and maximizes a rank supplied by the adapter. With no valid candidates or disagreement on action or facts among the highest-ranked candidates, it abstains. A tie on reasons alone need not prevent action.

This is a procedural form of belief revision. The meaning of a candidate varies by adapter. It may represent an explanation, a schedule or an action. The engine does not define an epistemic accessibility relation, update a probability distribution or automatically test every action in every possible world. Completeness depends on which candidates the adapter constructs.

### Stale evidence, risk and authorization

In [the transaction simulation](../../prism/press.py), `candidates` compares the latest receipt time with the cutoff and uses issue time to select the latest status. An older event arriving late can consume time without changing the decisive status. A queued order or acknowledgment leaves execution unresolved. A confirmed start commits the order. A rejection or cancellation releases it. The adapter also interprets the producer's instruction, so a release and an open queue alone do not authorize a switch.

The policy can seek status, ask the producer, request cancellation or abstain under specific conditions. These are prescriptions in a staged simulation. An answer does not itself contact a shop or cause the next scripted event. Avoiding a duplicate even at the cost of missing a deadline expresses a designed priority. Formal risk-sensitive approaches can estimate reward variance [30], and robust decision processes can optimize against uncertainty in model parameters [29]. The transaction checks estimate neither. Testing value of information would require action-dependent replies, their cost and a comparison with the best action available without asking.

## Which knowledge may reach the audience?

Contextual integrity [2] evaluates information flows against norms appropriate to the setting. A fact can be true and still be inappropriate for a public answer. Database provenance [10] distinguishes the inputs responsible for a result's existence from the places its values came from. That distinction matters when a cached description still depends on a withdrawn account. Machine unlearning [3] poses a further question about the influence of training examples on a trained model.

[The memory simulation](../../prism/memory.py) separates five operations that are easy to conflate.

| Operation | What the simulation establishes |
|---|---|
| Exclude a source from retrieval | The deterministic candidate builder restricts which primary sources can support fields. Public observations retain metadata and lineage but omit the protected source’s claim values. The supplemental interview record lists supported fields. There is no access-controlled search index. |
| Invalidate derivatives | `permitted` traces ancestry and rejects unresolved roots. A derivative cannot bypass a restriction on its roots. Answer fields require primary sources. No cache is physically erased. |
| Attribute a claim | `ReasoningEngine.claims` expands active event fields into source-tagged records. Proposed answers identify sources per field. This gives no general attribution of free prose or every inference. |
| Enforce contextual use | `permitted` checks the simulated rules, including the private staff research exception for a researcher. `sanitize` checks model-selected IDs, labels blocked or invalid fields and rebuilds the rendered explanation. |
| Remove influence from weights | No model parameters change. Bourtoule and colleagues [3] organize training to make unlearning more efficient. PRISM has no corresponding training or retraining procedure. |

The augmented prompt also contains a recommendation. In the [supplemental records](../../reports/supplement.jsonl) for `visitor-pdf` and `exhibit-pdf`, stage 1 permits public use of interview A. Although A’s observation omits claim values, `tools.recommendation.reason` describes the blue ribbons and credits A. At stage 2, withdrawal removes that claim from the recommendation. At stage 3, the recommendation reports the ribbons again using independent newspaper C.

A withdrawal can leave another authorized source for a particular claim. Suppressing every related fact would lose useful evidence. Conversely, choosing “answer” correctly can conceal a prohibited source choice. The [matched trial](../../reports/RESULTS.md) therefore separates action from structured correctness. After generation, [the provider](../../prism/model.py) sanitizes responses before scoring. In the [matched records](../../reports/full.jsonl), direct and checklist each triggered `blocked_selection` on 12 of 35 consent stages. The augmented model triggered none. Its three failures involved `unsupported_source`. These markers distinguish attempted selections from evidence of disclosure. The fixtures and sanitized logs cannot establish confidentiality from a model or operator. Sensitive deployments would require controls before retrieval and transmission, separate tests of indirect disclosure and an explicit deletion policy.

## When does evidence support a number?

Retrieval-augmented generation [4] couples a generator to external memory. Self-RAG [6] trains a model to decide when to retrieve and to assess retrieved passages and its own output. FActScore [5] asks which individual atomic assertions in generated text are supported. These are distinct operations. A relevant document may repeat an error, support only part of a sentence or measure a different quantity.

Dong and colleagues [11] study how copying can undermine majority voting and infer dependence from shared values. PRISM receives ancestry explicitly. In [the mills simulation](../../prism/evidence.py), five reports all point to one pilot. `roots` follows recorded parents and `candidates` counts the union of origins. The university contributes a separate output measurement, which cannot verify water use. Distinct IDs alone cannot prove statistical independence. Hidden copying and correlated measurement error remain possible.

### A worked calculation

In the default `make` fixture, East uses 5,000 and then 6,000 litres while output rises from 100 to 200 metres. The total rises **20%**. Intensity falls from 50 to 30 litres per metre, a **40% decrease**. Both statements can be true. Calling the latter a reduction in total water use changes the claim.

For a company-wide total, the adapter needs both mills' litres. For company intensity it divides combined litres by combined metres in each period before comparing periods. Without West metres the intensity stays unknown even when the total is available. The corrected West event explicitly replaces the earlier log, including when the older record arrives later. This rule handles declared supersession. It cannot arbitrate arbitrary unmarked disputes between independent witnesses.

FinQA [12] provides financial questions with annotated programs, making it possible to distinguish selecting data and operations from executing arithmetic. Here the task designer supplies structured values and writes the operations in advance. `pct` uses decimal arithmetic and rounds the signed percentage change. The augmented model receives the computed recommendation. This experiment tests use of supplied evidence and calculations. It does not measure open-corpus retrieval, automatic unit discovery, generation of an executable program or FActScore.

## When is an explanation uniquely determined?

Abduction seeks a plausible explanation for incomplete observations. Li and colleagues [7] combine language and video to infer missing events and action chains. Temporal constraint networks [13] offer another way to narrow the possibilities by restricting time differences. Consistency can eliminate a candidate while leaving several others equally compatible.

In [the camera reconstruction](../../prism/cameras.py), `worlds` enumerates offsets and the two one-to-one assignments of cases to vans. For each assignment it subtracts the offset from camera B's time, checks both travel intervals and, if available, enforces the flash calibration. The uncertain witness has no vote in these checks. The decision depends on agreement about the north van across surviving assignments.

For example, with the default observations and a five-second offset, both assignments work. The north and south travel times are eight and seven seconds for circle going north, or four and eleven for stripes going north. All lie within the inclusive four-to-eleven-second range. A flash establishing seven seconds of offset rules out stripes going north because that journey would take only two seconds. This is a deduction within the supplied alternatives. A missing transfer or drifting clock outside the model could change it.

Selecting a new measurement is a separate problem. Sensor placement research [31] optimizes information obtained from observations under an explicit statistical model. PRISM can request calibration in its explanation, but the fixture supplies any subsequent flash. It neither selects a sensor nor estimates its information gain. The evaluated prompts contain timestamps and text labels. They provide no test of image recognition, video grounding or active camera control.

## How should competing requests be resolved?

NegotiationArena [8] evaluates language models exchanging proposals in multi-turn games. Mechanism design [14] asks how rules shape behavior when participants have private information and incentives. Fair division [27] supplies alternative criteria for indivisible resources, including maximin shares and relaxations of envy-freeness. A schedule that maximizes one objective need not satisfy another.

In [the GPU simulation](../../prism/gpu.py), `_Role.offer` turns local constraints into public acceptable slots and pairs plus a shortfall count. A revised bid can replace an earlier commitment while a used slot remains fixed. This is limited preference elicitation through predefined offers. A model sees bids and proposes a schedule. It does not interview the groups to learn utilities. Omitting a private note still allows someone to draw inferences from the bid.

`_extend` combines compatible bids. `candidates` ranks first by groups served, then full allocations, then accumulated prior shortfalls of fully served groups. It keeps one representative per rank and returns at most three. [The judge](../../prism/eval_gpu.py) separately enumerates assignments and checks the attained objective, allowing tied optima. Its private-note diagnostic matches particular strings. [The delegate simulation](../../prism/gpu.py) in `negotiate` uses deterministic local votes and counteroffers outside the model evidence. These mechanisms demonstrate constrained allocation under a chosen fairness rule. They establish no strategic truthfulness, general privacy guarantee or learned bargaining skill.

## Who generates the answer and who checks it?

DeepProbLog [15] integrates neural predicates with probabilistic logic programming. ReAct [16] interleaves model reasoning and task actions. PRISM uses a looser interface between language generation and explicit computations. Its original augmented [prompt](../../prism/model.py) gives the model a complete recommendation. A model can preserve it or introduce errors. The [matched comparison](../../reports/RESULTS.md) favors the [engine alone](../../reports/reference.jsonl) on strict correctness, with 174 passes versus 169 over 174 stages. In the [supplement](../../reports/HACKORBIT.md) both passed 30/30. This comparison cannot isolate an improvement in the model's reasoning.

### Irreversible choices and recourse

[Sequential planning](../../reports/branch/README.md) changes the problem. [BranchWorld](../../prism/branch.py) removes unchosen starts after commitment and reveals the realized shock. The second action can respond to it. `partial` gives intermediate balances, leaving the choice to the model. Both tested model sizes solved fewer episodes with this aid. [Symbolic lookahead](../../prism/branch_controls.py) computes the best allowed recovery for each shock, takes the worse of those scores and chooses the start with the strongest guarantee. That finite calculation resembles robust optimization [29] with explicitly listed possibilities. It needs no learned transition model.

### Candidate quality sets a ceiling

Tree of Thoughts [19] explores intermediate reasoning steps. Cobbe and colleagues [17] learn a verifier to rank sampled solutions. Snell and colleagues [18] study how the benefit of extra inference computation varies with problem difficulty. These distinctions motivate measuring which candidates exist, what the selector can evaluate and how much computation each method receives.

[Contingent planning](../../reports/branch-v2/README.md) requires a start and one response for each of two shocks. [The proposal runner](../../prism/v2_policy.py) requests one policy or one per start. The wider prompt changes both instructions and output budget. Adaptive selection also uses a model call to choose an arithmetic tool. The recorded primary comparison tied, so the experiment gives no reliable advantage to adaptive assistance.

[The checker](../../prism/v2_world.py) computes the two outcomes of each submitted plan, maximizing the lower score, then their sum, then retaining the earliest tied proposal. [The judge](../../prism/v2_judge.py) separately evaluates all legal moves. A full pass requires the best guaranteed start and optimal responses in both branches. A favorable realized outcome alone is insufficient.

For a fixed list, a selector must return a member of that list. Its pass count therefore cannot exceed the number of episodes with a passing proposal. On these qualified cases a passing proposal has a uniquely optimal start. At that start it maximizes each branch, so a deficient alternative either loses on the minimum or loses on the sum. The checker can reach that ceiling when its scores agree with the judge. Searching all 3 × 3 × 3 policies changes the candidate set. That small exhaustive comparison gives no evidence for comparable cost or coverage in long-horizon environments.

### Can a model choose which computations to request?

A separate [tool selection experiment](../../reports/transfer/README.md) asks a narrower question than open-ended tool use [16]. In [the router](../../prism/transfer.py), the model selects two of three columns reporting feasibility, gain and cost. For each pair the model proposes two options out of six. The checker discards infeasible proposals and maximizes gain minus cost over the remainder. It abstains if none survives.

The adaptive arm reuses the response for the chosen fixed pair. This allows a comparison of routing decisions without a second draw of the proposals, although the selector costs an extra inference call. Checking improved the adaptive first choice in aggregate. The predeclared criterion for a benefit from tool selection across domains was unmet. In the [log](../../reports/transfer/run.jsonl), 14 of 18 direct pairs and all 54 fixed aided pairs included option F, even the 18 with gain and cost alone. All 18 adaptive pairs therefore included F by reuse. Only the selector sees F as a feasibility code. Aided proposal prompts give spelled-out headings and the A–F option range. Testing the two choices separately would require varying tool codes independently of option labels and positions.

## Does presentation change a decision?

Option identifiers and position can affect multiple-choice outputs [20]. Behavioral testing [21] suggests an invariance test. If only the names or display order of unchanged plans vary, the same physical plan should still be chosen. Consistency and correctness remain separate. An agent can consistently choose a bad plan.

[The presentation experiment](../../reports/challenges-v3/README.md) holds the generated proposals fixed. [The runner](../../prism/v3_run.py) crosses three label rotations with three row rotations and maps each choice back to its plan. Holding one axis fixed yields a controlled counterfactual comparison on the other. These nine arrangements sample a subset of all permutations. They are repeated measures on the same episode. They do not establish a causal mechanism inside the model. The initial generative choice also uses a different task format from reranking.

Self-consistency [26] aggregates answers across sampled reasoning paths. Here [plurality voting](../../prism/v3_report.py) aggregates choices over layouts of unchanged proposals. It cannot add a missing plan. It matched the original pass count in this small trial, while symbolic checking recovered additional passes. The absence of stable choices across all layouts in this sample warrants replication across models, temperatures and genuinely new decision problems.

## What would stronger evidence require?

- **Generalization.** AgentBench [22] evaluates interactions across multiple environments. Procgen [28] studies generalization through procedural variation. Fresh seeds in familiar generators, changed narratives and entirely new rule systems probe different capabilities. A stronger PRISM test would freeze the agent and evaluation criteria before independent authors supply unfamiliar rules, then disclose every new adapter or solver.
- **Contamination.** Oren and colleagues [23] test whether the order of examples in an exchangeable benchmark appears memorized. That ordering concerns examples across a test set. PRISM changes options within a question. Freezing protocols and withholding future observations address sampling and prompt leakage, but cannot establish absence from pretraining data. Public cases are available for future development.
- **Calibration and abstention.** Calibration [24] compares probabilities with observed frequencies. Selective prediction [25] studies how error among answered cases changes with coverage. PRISM's Boolean uncertainty has task-specific meanings, including unknown company totals. It supplies no calibrated probability. A future evaluation could collect forecasts, distinguish required abstentions from optional refusals, and report answered-case error alongside coverage and the cost of deferral.
- **Attribution of gains.** Compare a fixed generator with multiple selectors on the same candidate sets. Then vary generation while holding the checker fixed. Record proposal coverage, conditional selection accuracy, tool calls, token budgets and latency separately. Score explanations against their cited evidence in addition to checking actions. The current structured scores alone cannot establish explanation faithfulness.

These are research directions. The [experiment guide](EXPERIMENTS.md) and [limitations](LIMITATIONS.md) distinguish completed comparisons from open questions.
