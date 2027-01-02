# Findings from recorded experiments

[Study designs and raw data](EXPERIMENTS.md) · [Scoring and replay](METHODOLOGY.md) · [Limitations](LIMITATIONS.md)

The clearest evidence for verification comes from **holding the proposals fixed**. A checker can rescue a bad choice when a better proposal exists. Supplying an entire answer, adding intermediate arithmetic and choosing which tool to call are different interventions. The recorded results diverge across them.

## How much of the decision did the engine solve?

In the [matched trial](../../reports/RESULTS.md), the [engine alone](../../reports/reference.jsonl) outperformed the augmented model. The 1.5B model saw its complete recommendation, including the structured fields needed to pass. Each cell gives **strict passes · action-only passes**. Both use the stage count in that row.

| Family | Stages | Direct | Checklist | Engine + model | Engine alone |
|---|---:|---:|---:|---:|---:|
| Print shop | 62 | 1 · 42 | 0 · 39 | 62 · 62 | 62 · 62 |
| Consent | 35 | 0 · 32 | 0 · 28 | 32 · 35 | 35 · 35 |
| Water | 33 | 0 · 18 | 0 · 18 | 33 · 33 | 33 · 33 |
| Cameras | 22 | 0 · 4 | 0 · 1 | 20 · 20 | 22 · 22 |
| GPU | 22 | 0 · 0 | 0 · 0 | 22 · 22 | 22 · 22 |
| All | 174 | 1 · 96 | 0 · 86 | 169 · 172 | 174 · 174 |

The [stage records](../../reports/full.jsonl) show why strict and action scores differ. Direct chose the right print action 42 times but asserted certainty on all 45 unresolved print stages. A correct release decision could still select unsupported sources. Across all families, direct and augmented both passed one stage strictly, augmented alone passed 168, direct alone passed none and both failed five. Whole episodes with every stage correct numbered 0, 0, 62 and 65 out of 65 in table order.

**Post-hoc constant decisions.** All 35 consent targets call for `answer`. The strict judge can test whether the selected sources are authorized, but the action score cannot test withholding an entire answer. In print, always choosing `seek_status` matches 41/62 actions against 42/62 for direct. Setting `uncertain` to true and `tradeoff` to false with that action also passes those 41 stages strictly.

All five augmented departures from the recommendation failed. The consent errors involved unsupported sources at seed 1008 stage 2 and seed 2001 stages 1 and 2. Camera seed 1008 yielded wrong identities at both stages. This tests whether a model preserves a computed decision. The observed gains over direct prompting cannot be assigned to better independent model reasoning.

### Earlier trial and prompt diagnostic

On [12 original stages](../../reports/live.jsonl), the 0.5B model passed 1, 1 and 8 strictly under direct, checklist and augmented conditions. Action counts were 6, 5 and 10. In the water task the model used the 20% increase in total litres for a measure that fell from 50 to 30 litres per metre. In GPU scheduling it misreported the shortfall weight of its chosen groups.

On the five selected augmented stages, 0.5B scored 1/5 with the original prompt and [1/5 after revision](../../reports/recheck.jsonl). The larger checkpoint scored [5/5 before revision](../../reports/legacy15.jsonl) and 5/5 in the same subset of the matched trial. This diagnostic found no strict gain from the revision. It cannot establish a general scaling effect.

### Targeted supplement

Across [30 scored stages](../../reports/supplement.jsonl), direct, checklist, augmented and engine-only strict counts were 3, 3, 30 and 30. Action counts were 21, 21, 30 and 30. All six baseline strict passes across the two conditions came from consent. Each baseline missed eight of 20 print actions. Every augmented response preserved the scored recommendation. Each mode had 25 distinct serialized prompts across those 30 stages. Four print timelines (`rejected`, `cancelled`, `cancel-race` and `unresolved`) repeated the original print prompt at stage one. The cancelled and cancel-race timelines also shared stages two and three. That leaves 24 distinct new prompts per mode relative to the matched trial. All scores retain the 30-stage denominator.

The [supplement report](../../reports/HACKORBIT.md) also documents a deterministic withdrawal exercise. Two restricted fields × three derivative records × two public uses gave 12 exposure opportunities. A name filter retained all 12 restricted instances. Provenance retained none, kept all six independently supported departure instances and preserved nine of nine fields for private research. These are correlated fixture checks.

## Can an agent recover after commitment?

The [sequential results](../../reports/branch/results.json) separate start quality from the final decision. Each column uses the same 24 episodes. Uniform entries are exact expectations rounded for display.

| Policy | Robust start | Optimal finish | Both |
|---|---:|---:|---:|
| Uniform legal play | 8 | 10.17 | 3.33 |
| Greedy | 19 | 24 | 19 |
| Symbolic lookahead | 24 | 24 | 24 |
| 1.5B direct | 15 | 8 | 4 |
| 1.5B with balances | 10 | 8 | 2 |
| 7B direct | 13 | 13 | 7 |
| 7B with balances | 12 | 10 | 4 |

Balances reduced observed joint success at both sizes. At 1.5B the assisted condition lost two direct successes and gained none. At 7B it lost three and gained none. The exact paired two-sided p-values were 0.50 and 0.25 respectively. These small differences do not establish systematic harm. The larger direct model made fewer robust starts than the smaller one yet finished more often optimally.

In [7B episode 10](../../reports/branch/large.jsonl), both modes committed to A. Direct picked Z for area 231. With balances the model picked Y for 216. In episode 11, assisted play finished optimally after choosing A, while the robust start was B. Recovery could not erase that planning error. Although optimal replies differed across shocks, a fixed reply could still match the best guarantee in eight mural cases and zero console cases, as detailed in the [method](../../reports/branch/METHOD.md).

## Does a checker compensate for weak generation?

The [contingent study](../../reports/branch-v2/results.json) counts complete policies out of 24. “Three” uses the model’s choice. “Checked” reuses the same three candidates. The fixed ledger had no single-proposal condition.

| Input | 1.5B one | Three | Checked | 7B one | Three | Checked |
|---|---:|---:|---:|---:|---:|---:|
| Direct | 3 | 0 | 0 | 1 | 2 | 4 |
| Whitespace | 3 | 2 | 3 | 2 | 3 | 4 |
| Fixed ledger | — | 1 | 1 | — | 2 | 3 |
| Adaptive tool | 2 | 0 | 1 | 2 | 2 | 2 |

**The primary 7B comparison tied at 2/24.** Direct selection from three and adaptive selection with checking shared one success, each won one alone and both failed 21 (exact paired p = 1). Increasing the direct proposal budget changed self-selected passes from one to two at 7B and from three to zero at 1.5B. The adaptive checker trailed the checked whitespace control at 7B.

Checking [7B direct proposals](../../reports/branch-v2/large.jsonl) recovered episodes 9 and 23, with no losses (exploratory p = 0.50). In episode 23 the model selected AXY. The checker selected BZY, committing to B and taking Z for P or Y for Q. The winning plan was absent from 20 of 24 direct sets and 22 of 24 adaptive sets. Checking could not repair omissions. With direct proposals, the 7B checker found 18 robust starts, six starts with correct realized responses and only four complete policies.

The 7B model self-selected A in all 96 wide decisions across conditions, including five shared completions. The [1.5B model](../../reports/branch-v2/small.jsonl) did so in all 24 direct wide decisions. A was optimal in 13 cases, accounting for both direct wide start scores. The 7B tool selector requested the C forecast 17 times and B zero times. Neither pattern identifies its cause.

Uniform policies yield 24/27 ≈ 0.89 expected full passes. Uniform proposals with one per start and checking yield 24/9 ≈ 2.67. The winning replies must both be present for the best start. This control changes breadth and selection together. Searching all 27 policies passed 24/24 under known rules.

**Post-hoc control using the sampling rule.** The [eligibility filter](../../prism/v2_judge.py) ensures the winning start requires different replies to the two shocks. The original checked control draws from all nine ordered reply pairs per start. Drawing independently from only the six distinct-reply pairs instead gives 216 possible triples, one proposal for each start. In every case, 36 triples pass with the same checker. The expected total of 4/24 matches the observed checked 7B direct score. The prompt omitted this filter. The numerical match neither establishes equivalence nor explains the model’s choices.

## Does the same plan survive relabeling?

The [ranking results](../../reports/challenges-v3/results.json) give **0/12** cases with the same physical choice across all nine arrangements. Changing only letters produced switches in 15/36 fixed-order groups. Changing only order produced switches in 28/36 fixed-label groups. Ferry contributed 8/18 and 17/18 respectively, festival 7/18 and 11/18. Both comparisons reuse the same [108 ballots](../../reports/challenges-v3/run.jsonl). Of these, 25 passed. Letter counts for A, B and C were 31, 35 and 42. Row counts from first to last were 21, 48 and 39.

Generation favored A in 12/12 cases. Its original choices passed 3/12, as did plurality with no ties. Voting gained episode 6 and lost episode 4. Checking passed 5/12, retaining all original successes and adding episodes 2 and 6. The other seven sets lacked the optimum. Exhaustive search passed 12/12. Presentation mattered during re-ranking. The changed task format leaves the generation preference unexplained.

## Did tool selection transfer?

In the [14B pilot](../../reports/transfer/results.json), adaptive checking **failed the predeclared across-domain criterion**. The three domain columns count checked passes. The first-choice column omits checking.

| Proposals | First /18 | Checked /18 | Garden /6 | Beacons /6 | Runes /6 |
|---|---:|---:|---:|---:|---:|
| Direct | 2 | 6 | 3 | 1 | 2 |
| Feasibility and gain | 2 | 6 | 3 | 2 | 1 |
| Feasibility and cost | 2 | 5 | 3 | 1 | 1 |
| Gain and cost | 2 | 8 | 3 | 2 | 3 |
| Adaptive | 1 | 7 | 3 | 2 | 2 |

Adaptive checking gained six and lost one against direct first choice (p = 0.125), gained three and lost two against checked direct (p = 1), and gained one and lost none against checked feasibility and gain (p = 1). No primary contrast met 0.05/3. The observed gain over checked direct came entirely from beacons in aggregate. The best fixed pair was identified after comparison.

Checking the same adaptive proposals raised passes from 1/18 to 7/18. The prescribed hindsight comparison reached 9/18 by taking the best of the three recorded checked aid responses on each case. Uniformly checking two distinct proposals yields 90 winning case–pair combinations out of 270, equivalent to 6/18 in expectation. Exhaustive search passed 18/18 by design.

**Post-hoc routing analysis.** All three checked aid combinations passed the same five cases and all failed on nine. Only four cases allowed routing to change correctness. The adaptive selector succeeded on two of those four. In the garden domain, every combination and checked direct passed the same three cases and failed the other three. Strict improvement in every domain was therefore impossible given these responses. Against checked direct and checked feasibility and gain separately, hindsight gained three passes and lost none. Even this best possible improvement yields a two-sided exact paired p-value of 0.25 against each. This calculation describes the limits of the recorded choices.

**Post-hoc proposal rules.** New proposals can exceed the 9/18 bound. We ranked options using only two displayed columns at a time, preserving A–F order for ties. Ranking feasible options by descending gain missed only rune index 2, where D and E tied on gain but E cost less. Ranking all options by descending gain minus cost missed only rune index 0, where A was infeasible. Each rule passed 17/18 on its first choice and 18/18 when the [original checker](../../prism/transfer.py) evaluated its top two. Neither rule consulted the answer key to propose options.

The [router log](../../reports/transfer/run.jsonl) contains eight feasibility–gain, seven feasibility–cost and three gain–cost selections. Option F appeared in 14/18 direct pairs and all 54 fixed aided pairs, including 18/18 with gain and cost alone. The adaptive arm reused 18 of these fixed responses, so its 18/18 adds no independent observations. Only the [selector](../../prism/transfer.py) receives F as a feasibility code. Aided proposal calls show spelled-out headings and the A–F range. These counts cannot isolate effects of tool codes on routing or of option labels, order and decoding on proposals. The trial provides no reliable evidence for adaptive tool selection beyond the benefit of checking available candidates.
