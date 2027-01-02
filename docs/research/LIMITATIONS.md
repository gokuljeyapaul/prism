# Limits of the evidence

[Findings](FINDINGS.md) · [Methods](METHODOLOGY.md) · [Study records](EXPERIMENTS.md)

PRISM has demonstrated that small, explicitly specified tasks can expose failures in decisions, proposal generation and selection. The central open question is how much of the observed benefit survives when the system must discover the relevant representation, cope with incomplete rules and act over longer horizons.

## What can explain the scores?

| Threat | Why it matters here | A useful next test |
|---|---|---|
| Answer supplied by design | In the [matched study](../../reports/RESULTS.md), the augmented model can reproduce the entire computed decision. The engine alone scored higher. | Cross engine-only, answer copying, intermediate evidence and model revision on fresh cases. Measure corrections and regressions separately. |
| Action imbalance | A post-hoc tally found that always answering matches 35/35 consent actions. Always requesting status matches 41/62 print actions. | Include both whole-answer withholding and answering in consent cases. Score permission for each field separately. |
| Unequal resources | The checklist, balances and recommendations lengthen inputs. Wider policies also change grammar and output limits. Routing adds a call. | Match calls and token budgets against independent candidate generation and fixed tools. Report cost per solved case. |
| Imperfect controls | The [whitespace control](../../reports/branch-v2/PROTOCOL.md) matches slot length within a budget. Repeated space tokens can themselves change behavior. | Include a content-matched neutral control and test several prompt renderings fixed before sampling. |
| Ceiling from available proposals | A checker can improve selection only within the submitted set. The full planner knows the transition and payoff rules. | Report optimal-policy coverage, selection conditional on coverage and search cost as the action space grows. |
| Small, dependent samples | Stages share histories. Policies face the same cases. The [108 ballots](../../reports/challenges-v3/run.jsonl) reuse just 12 candidate sets. Some conditions even reuse completions. | Size a paired study for a prespecified difference, sample more task families and account for clustering by task and episode. |
| Label and order effects | Cyclic layouts balance letter and position for each plan but cover only some permutations. Generation keeps a fixed ordering. In the [routing pilot](../../reports/transfer/README.md) option and tool alphabets overlap. | Randomize aliases and rows independently at generation and ranking. Separate tool codes from option names. |
| Camera shortcut | The [generator](../../prism/cameras.py) makes the witness guess opposite the route. Reversing the visible guess agrees with 15/15 determinate north identities in the [matched log](../../reports/full.jsonl), including one base stage. It cannot flag the seven ambiguous stages. We have no evidence that a model used the shortcut. | Vary witness reliability independently of route and compare answers at fixed timestamps. |
| Selected cases | Uniqueness, feasibility and differing optimal replies are deliberate eligibility filters. The prompt diagnostic revisits known failures. | Freeze a new draw that also includes ties, infeasible decisions and cases where no information request helps. Report strata separately. |

A **post-hoc sensitivity check** illustrates how eligibility affects the contingent study. The winning policy must use different replies. Restricting the uniform checked control to those pairs raises expected passes from about 2.67 to 4 out of 24. This extra information was absent from the model prompt. A future study could vary whether the best replies coincide and publish controls for both groups.

## How far do results transfer?

The original five families are authored simulations with domain-specific adapters. Narrative changes reuse mechanics. Even different seeds can give identical visible inputs, as in the first water observations at seeds 1002 and 1008 ([replay test](../../tests/test_published.py)). The [supplement](../../reports/supplement.jsonl) also reuses inputs. Its 30 scored stages contain 25 distinct prompts per mode and only 24 new ones relative to the matched trial. Four print cases repeat the original first stage and two share their next two stages. The development team knew the templates. A change in language or character names provides limited evidence for transfer.

The later studies froze sampling procedures before drawing new instances. The contingent tasks use separate AI authors under a common start–shock–reply structure. The 14B pilot extends the task mechanics while retaining a six-option feasibility and net-value interface. Its public calculators already encode domain knowledge. New models, rules, action formats and budgets vary together across studies. These comparisons cannot isolate scaling or establish zero-shot reasoning on arbitrary domains.

**Post-hoc checks of the routing pilot** reveal two limits. First, only four cases gave the selector a chance to change correctness. All checked routes matched checked direct on every garden case, making the across-domain criterion unreachable with those responses. Estimate how often tools disagree on correctness in a separate development sample before choosing the evaluation size.

Second, the 9/18 hindsight ceiling covers only the three recorded aided responses per case. Both [simple ranking rules](FINDINGS.md) achieved 17/18 alone and 18/18 with checking. Test these rules prospectively on fresh draws where high gains more often coincide with large costs or infeasibility.

The logs and generated cases are public. Reusing them measures regression performance. The samples cannot rule out similar problems in pretraining or later contamination. A stronger transfer study would freeze a system before independent authors supply unseen interfaces, quarantine evaluation instances, record all exclusions and publish the full outcomes after scoring.

## What does a pass leave untested?

- **Explanation and uncertainty.** Structured fields can pass alongside a weak rationale. A binary uncertainty flag does not measure probability calibration. Future evaluations could elicit confidence, score calibration and measure the cost of mistaken action versus abstention.
- **Language and perception.** Small authored vocabularies, structured records and constrained decoding simplify interpretation. Camera inference receives descriptions and timestamps. It does not test image recognition, tracking or sensor noise.
- **Consent and confidentiality.** The [renderer](../../prism/memory.py) operates on explicit source permissions and known dependencies. A blocked selection is distinguishable from an actual disclosure. These checks establish neither deletion from model weights nor security against inference through paraphrases, caches or adversarial queries. The scheduling judge’s private-phrase check has limited coverage.
- **Negotiation and fairness.** Deterministic delegates, public offers and a specified shortfall objective permit evaluation against an enumerated optimum. Simulated agreement cannot establish truthful preference revelation, strategic robustness or a generally fair allocation rule.
- **Long-term consequences.** In the snapshot study an incorrect action cannot change later observations. The sequential study changes state but ends after two choices, with only one shock realized per case. A good finish can follow a poor start. The contingent study grades both possible replies under known mechanics. Open-ended information gathering, delayed costs and recovery under model misspecification remain untested.
- **Tool-use efficiency.** In the routing pilot all columns are computed for the fixed arms. The selector acts once before seeing results. Identifying the strongest fixed pair after comparison is exploratory. The logs cannot demonstrate savings or adaptive multi-step tool use.

## Evaluation integrity

Separate judging functions help catch errors in reasoning code. They still share task definitions and fixtures, and sometimes exercise the same simulator transitions. Two implementations can agree on an incorrect specification. The [runner boundaries](METHODOLOGY.md) separate prompts from keys at evaluation time. Static replay files deliberately contain answers. They cannot enforce blinding or access control.

One greedy completion per condition gives no estimate of sampling variability. Sparse paired differences and exploratory comparisons make a null result weak evidence for equivalence. The routing pilot’s correction applies to its three named overall contrasts only. Differences in runtime, hardware, caching and model files limit exact inference replication. Recomputing scores from logs checks internal consistency and cannot authenticate the original model run.

A priority for the next study is to separate **generation from selection** under equal budgets on independently held-out tasks. Freeze the checker, compare a fixed tool policy, a learned or prompted selector and extra unaided proposals, then measure how often each produces a winning candidate and how often the selector finds it. Include a search baseline wherever exhaustive grading is still feasible.
