# PRISM — Reasoning Beyond the Prompt

*An extensible framework for evidence-grounded AI reasoning, uncertainty-aware decision-making, and systematic evaluation across diverse environments.*

**Research report · Software and recorded experiments · Independent project**

## Abstract

When a language model receives a correct decision and repeats it, what has the system demonstrated? PRISM separates evidence processing, proposal generation, selection and structured evaluation in small simulated environments. In a matched trial, a direct Qwen2.5 1.5B model passed 1 of 174 stages under strict grading. With a complete recommendation it passed 169. The deterministic engine that supplied the recommendation passed all 174. We therefore tested weaker forms of assistance. Intermediate balances coincided with fewer successful sequential plans. Verification recovered some correct proposals, but proposal quality limited its reach. A presentation study found that no physical plan remained selected across all nine layouts of any of 12 cases. A separate 14B routing pilot missed its cross-domain criterion. On the recorded garden proposals, no routing choice could have satisfied it. These results support explicit evaluation of **where a decision comes from**. They leave the benefit of adaptive model reasoning unresolved.

## 1. Introduction and motivation

An order list can be empty because an order failed, or because the list was captured before submission. In the second case, repeating a request can create a duplicate. Extra context alone does not determine whether a new action is authorized. Similar distinctions recur when an article copies a source, an interview loses consent or an apparent contradiction arises from clocks that disagree.

The research question is whether explicitly representing evidence, provenance, uncertainty, alternative explanations and constraints improves decision reliability relative to direct prompting. We use *epistemically grounded* to mean that the system distinguishes observations, their support and the actions the current information warrants. The broader design goal is to help a model reason from unstructured context. We did not test that comparison. Even the direct model received structured observations, rules and a response schema. PRISM does not provide a formal guarantee that its evidence is true.

We contribute a reusable interface for staged observations and checks, a collection of auditable simulation studies and a comparative analysis of the roles of tools, model outputs and verification. The algorithms for an individual world can be highly specialized. The empirical question is which benefits persist as we remove information from the aid or change the task.

## 2. Related work

Reference numbers resolve to the [annotated bibliography](docs/research/REFERENCES.md). Decision-making under partial observability [1] motivates keeping alternatives alive until a discriminating observation arrives. PRISM uses finite symbolic checks and explicit uncertainty flags. It does not estimate a posterior or optimize an information-gathering policy. Contextual integrity [2] and data provenance [10] distinguish permission to use a fact from the existence of a derivation. Blocking retrieval differs from training-data deletion [3].

Retrieval-augmented generation [4] and atomic factual evaluation [5] motivate asking what supports each field. The simulation already supplies structured records and dependencies. Real source-dependence estimation [11] and financial question answering [12] involve additional inference. Temporal constraint networks [13] motivate testing route feasibility. The handoff study uses text about camera events, whereas multimodal abduction [7] grounds reasoning in video. NegotiationArena [8] evaluates negotiators. Our scripted resource delegates illustrate changes to a feasible agreement and the separate model trial scores schedule proposals.

Verifier-guided sampling [17] and work on allocating inference compute [18] suggest separating proposal recall from selection quality. Here the verifier executes public domain rules. It does not learn a reward model. Sensitivity to option identifiers [20] motivates comparing decisions in physical coordinates. Unlike self-consistency over sampled reasoning paths [26], our vote aggregates greedy choices under different presentations. See the [literature review](docs/research/FOUNDATIONS.md) and [contribution matrix](docs/research/RESEARCH_MATRIX.md) for boundaries.

## 3. Questions and hypotheses

Our **retrospective hypothesis** is that adding an engine’s complete evidence-based recommendation to the structured prompt increases strict stage passes over direct prompting or a generic checklist. This prediction concerns the combined system. A separate comparison with the engine alone measures how often model revision helps or harms.

The questions below synthesize the program after the experiments. Each [study protocol](docs/research/EXPERIMENTS.md) defines its own prospective comparisons where available.

1. **Evidence.** Does a system with an explicit recommendation pass more structured checks than a direct or checklist model? Does the model add value beyond the engine?
2. **Planning.** If the model must generate the decision, do intermediate calculations improve robust commitments and recovery?
3. **Verification.** Can checking the same proposals recover more solutions? Is sufficient information present in the proposals?
4. **Consistency.** If plans and evidence are fixed, is the chosen plan invariant to label and row changes?
5. **Transfer.** Can a model select combinations of partial aids that outperform unaided generation, checked direct proposals and a fixed checked pair across new domains?

## 4. Framework and evidence representation

**PRISM Core** stores the visible history. Events have identities, times, payloads and explicit links. Active evidence excludes directly replaced IDs. Resolving parent links can reveal shared origins. Adapters construct candidates, constraints and ranks. The deterministic path filters candidates and can abstain on incompatible top-ranked outputs. The candidate description supplies the explanation. A model response can differ from the computed decision and is scored as submitted after any specified parsing and sanitization. A fluent explanation earns no independent credit.

**PRISM Arena** supplies fictional cases. At each original stage, a snapshot excludes future event groups. A new observation changes the active facts and can invalidate an earlier hypothesis. The print adapter distinguishes a delayed acknowledgment from conclusive rejection. The museum applies restrictions to claims and their derivations. Water accounting separates plant and company scope. Camera calibration eliminates incompatible routes. The scheduler compares public feasible bids with an explicit priority order. These rules do not emerge from the shared representation.

**PRISM Research** also uses distinct transition models and evaluation runners. The original stage sequence advances regardless of the answer. In sequential planning a first action changes subsequent choices. In contingent planning the model specifies both responses in advance. The transfer pilot tests a narrower common choice interface. These are related experiments with distinct execution paths. See the [architecture diagram](docs/research/FRAMEWORK.md) and [source map](docs/research/IMPLEMENTATION_MAP.md).

## 5. Design and experimental configurations

We analyze existing runs. No new model completions were sampled for this publication. The [methods](docs/research/METHODOLOGY.md) give settings, prompts, sampling procedures and commands. The [artifact index](docs/research/EXPERIMENTS.md) locates the raw and derived records, including historical diagnostics. Local trials used quantized Qwen2.5 Instruct models with greedy decoding. In the matched trial all three model conditions shared structured stage observations. Only the assisted condition received a complete computed decision. The assistance conditions vary information, prompt length and sometimes call budget. Comparisons of the same recorded proposals under different selectors isolate selection more closely than comparisons between separately generated sets.

In a two-shock task let u(a,s,m) be the payoff for start a, shock s and response m. A robust start maximizes the minimum over shocks of the best attainable response payoff. Sequential success also requires the best response in the reached state. Contingent success checks responses to **both** shocks. A realized success alone cannot establish that a complete policy was sound. When each case has one passing plan, a checker restricted to the submitted set can succeed only if the set contains that plan. Thus proposal coverage bounds success. The same bound applies to the transfer pilot's unique winning option.

## 6. Results

### Evidence-grounded decision-making

[Matched trial](reports/RESULTS.md) · 65 episodes · 174 paired stages · 522 model calls. Each entry counts passes, with the same 174 stages in each column.

| Metric | Direct | Checklist | Engine + model | Engine alone |
|---|---:|---:|---:|---:|
| Strict | 1 | 0 | 169 | 174 |
| Action only | 96 | 86 | 172 | 174 |

Strict grading includes applicable structured facts and uncertainty. An action-only match can mean choosing the right publication scope despite wrong quantities, or answering despite selecting an unauthorized source. The engine supplied a **complete candidate decision**. The assisted model lost three consent stages to unsupported source choices and two camera stages to incorrect identities. The large direct-to-assisted contrast measures a change to the whole system. It does not identify a gain in the model's reasoning ability. [Failure analysis](docs/research/FINDINGS.md) includes the earlier 0.5B trial, the targeted prompt comparisons and the [supplement](reports/HACKORBIT.md). In the supplement, the engine and assisted model each passed 30/30. Those 30 stages yielded 25 distinct prompts per mode, of which 24 were new relative to the matched trial.

**Post-hoc action controls.** Always choosing `answer` matches all 35 consent actions. These cases test source permissions but cannot distinguish when to withhold an entire answer. Always choosing `seek_status` matches 41/62 print actions, one fewer than the direct model. Adding uncertainty and reporting no tradeoff passes those same 41 stages strictly.

### Sequential planning under uncertainty

[Two-turn study](reports/branch/README.md) · 24 episodes. With 1.5B, direct play solved 4/24 versus 2/24 with partial balances. With 7B the corresponding counts were 7/24 and 4/24. Greedy symbolic play solved 19/24 and lookahead 24/24. Both models showed a descriptive decline. The aid changes the representation and length, and the two policies can reach different second states.

### Contingent policy reasoning

[Complete policies](reports/branch-v2/README.md) · 24 new episodes. Moving from one direct plan to a choice among three changed 7B success from 1/24 to 2/24 and 1.5B from 3/24 to 0/24. Checking the same 7B direct proposals yielded 4/24. The model-selected tool plus checking yielded 2/24, tied with the model's direct choice. The whitespace control with checking reached 4/24. Search over all 27 policies solved 24/24. These small comparisons do not establish a general benefit from breadth, semantic assistance or adaptive selection.

**Post-hoc sensitivity to sampling.** With one uniform proposal per start and checking, the original control expects 24/9 ≈ 2.67 passes over 24 cases. The case filter guarantees different optimal replies to the two shocks at the winning start. Restricting draws to distinct replies raises the expectation to 4/24. This matches checked 7B direct numerically, but uses knowledge of the filter absent from the prompt.

### Decision consistency and presentation bias

[Counterbalanced study](reports/challenges-v3/README.md) · 12 fresh episodes. After generating three proposals, the 7B model ranked the fixed set nine ways. The selected physical plan changed in 15/36 groups varying labels alone and 28/36 varying order alone. Each group includes three layouts. No episode was stable across all nine. Original and plurality decisions each passed 3/12, checking passed 5/12 and exhaustive search passed 12/12. The 108 rankings are repeated measurements. The re-ranking task changes the generation format and cannot explain the earlier constant choice of A by itself.

### Adaptive tool selection

[Transfer pilot](reports/transfer/README.md) · 18 fresh cases · 90 calls. The 14B model chose two aids among feasibility, gain and cost. Its own assisted first pick passed 1/18 versus 2/18 unaided. Checking raised those totals to 7/18 and 6/18 respectively. Against checked direct proposals the adaptive method won three cases and lost two, with four shared passes and nine shared failures. The two-sided exact paired p-value was 1.0. The strongest fixed pair in hindsight, gain and cost with checking, passed 8/18. The predeclared fixed feasibility-and-gain comparator passed 6/18. The strict across-domain improvement criterion failed. Choosing the best of the three recorded checked responses per case in hindsight reached 9/18. Exhaustive evaluation of six options passed 18/18.

**Post-hoc analysis of routing opportunities.** All three checked aid combinations passed five cases and all failed nine. The router succeeded on two of the four cases where its choice mattered. On all six garden cases, every combination matched checked direct case by case. Given these responses, strict improvement in every domain was impossible. Even hindsight gained just three passes with no losses against each of checked direct and checked feasibility and gain. The smallest attainable two-sided paired p-value for improvement against either was 0.25.

## 7. Negative findings, ablations and threats to validity

The strongest counterexample to a model-centric interpretation is the original engine's perfect recorded score. Later studies remove the answer-shaped recommendation, but also change tasks, models and metrics. Those changes prevent a causal decomposition across studies. Within a study, identical candidate sets make ranking comparisons interpretable, yet a hand-coded checker can enjoy a structural advantage. The policy benchmark's unique robust optimum and one proposal per start favor exact checking. An exhaustive control has access to all public mechanics and can afford small enumerations.

The [camera generator](prism/cameras.py) makes the volunteer guess the opposite of the actual route. The solver ignores the guess, but models see it. Reversing it identifies the north case on all 15 determinate stages in the matched trial. It gives no rule for abstaining on the other seven. We cannot tell whether the model used this shortcut.

The transfer pilot used fresh domains from separate AI authors within one required interface. Option F appeared in 14/18 direct pairs and all 54 fixed aided pairs, including all 18 with gain and cost alone. The 18 adaptive pairs reuse selected fixed responses. Only the [router request](prism/transfer.py) uses F as the feasibility code. Aided proposal requests spell out the aid names and label columns A–F. The pattern cannot identify why the model chose particular tools or options.

The 9/18 hindsight bound applies only to the recorded aided model proposals. In a **post-hoc check**, two simple rules each reached 17/18 on the first choice and 18/18 after checking the top two. One ranked feasible options by gain. The other ranked all options by gain minus cost. Both used only the corresponding two displayed columns and broke ties in label order. This cohort offered little room to improve on either rule.

The original narrative transfers and the new generator draws do not establish broad out-of-distribution competence. Shared rules, correlated stages, equal inputs in some cases and limited replications restrict statistical inference. Public logs allow replay but do not establish training-set exclusion or authenticate model executions. The [limitations register](docs/research/LIMITATIONS.md) gives additional threats and scope restrictions.

## 8. Future work and conclusion

A useful next experiment would compare several independent proposals against a single longer generation under matched compute. Randomize labels separately from positions and require a held-out task author to supply different response structures. Record proposal coverage, conditional selection accuracy, abstention, cost and performance after targeted retries. Specify failure handling and a paired analysis before sampling.

PRISM makes it possible to locate some failures at the boundaries between evidence, proposals and selection. The clearest success here is exact verification on small explicit tasks. Whether an agent can reliably decide **how** to reason in a less structured environment remains open.

## Academic references

The [numbered reference list](docs/research/REFERENCES.md) supplies authors, venue, year, canonical links and the scope of each citation. The [foundations chapter](docs/research/FOUNDATIONS.md) connects those results to the mechanisms discussed here.

## Acknowledgments

The initial five motivating scenarios were adapted from problem statements published by HackOrbit (January 1–2, 2027). We acknowledge HackOrbit for the original problem formulations. PRISM's research framework, implementation, simulations and experimental evaluations are presented as independent work.
