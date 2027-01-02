# PRISM Challenges v2 · Can a model plan for both shocks?

**The primary comparison tied at 2/24.** With three proposals per episode, Qwen2.5 7B chose two fully correct plans directly. With a model-selected tool and symbolic checking, the system also solved two. Only one success overlapped. The clearest diagnostic was a different comparison. Checking the original unaided proposals recovered two additional solutions. In most episodes the winning plan was absent from the proposals altogether.

[Try the recorded policies under Benchmarks](https://gokuljeyapaul.github.io/prism/) · [Protocol frozen before sampling](PROTOCOL.md) · [Methods and reproduction](METHOD.md) · [Results JSON](results.json) · [1.5B raw calls](small.jsonl) · [7B raw calls](large.jsonl)

## The test

Commit to a start and prescribe a response for each of two shocks before learning which happens. The simulator then executes the branch for the actual shock. A full pass requires the best guaranteed start and an optimal follow-up for **both** shocks. Repeating the same follow-up always sacrifices guaranteed value at the best start. A correct realized outcome alone earns no full pass.

The 24 fresh cases come from two separately assigned AI domain authors. Ferry dispatch allows one-way substitution of spare express berths. Festival production clips negative inventory and awards bonuses for complete bundles. The generators, prompt interface, budgets, model pins, sample selection and primary comparison were [frozen before drawing the instances](https://github.com/gokuljeyapaul/prism/commit/c7fe76255362527a41fec983ca5be35911b86175). The task rules were visible during integration. These are held-out instances within a shared design, not an independent human study. The cases are now public.

## Full passes out of 24

“Three” means one model proposal per start and the model’s own choice. “Checked” reuses exactly those proposals. The verifier ranks by the worse score, then the sum, then earlier proposal. It cannot generate a missing plan. A correct proposal always wins given this sample's unique best start.

| Assistance | 1.5B one | 1.5B three | 1.5B checked | 7B one | 7B three | 7B checked |
|---|---:|---:|---:|---:|---:|---:|
| Direct | 3 | 0 | 0 | 1 | 2 | 4 |
| 96 space tokens | 3 | 2 | 3 | 2 | 3 | 4 |
| Fixed ledger | — | 1 | 1 | — | 2 | 3 |
| Model-selected tool | 2 | 0 | 1 | 2 | 2 | 2 |

Fixed ledger was specified only for three proposals. Short and wide have different instructions and output caps. They test structured search breadth, not hidden reasoning. The whitespace comparison holds planning input length fixed within a budget. The adaptive selector costs a separate inference call.

| Control | Best start /24 | Start and realized response /24 | Full policy /24 |
|---|---:|---:|---:|
| Uniform plan, exact expectation | 8 | 2.67 | 0.89 |
| Three random proposals with checker, exact expectation | 17.33 | 6.83 | 2.67 |
| Full symbolic search over 27 policies | 24 | 24 | 24 |
| 7B direct, three proposals | 13 | 3 | 2 |
| 7B direct, checked | 18 | 6 | 4 |
| 7B adaptive, checked | 18 | 5 | 2 |

**Symbolic contribution.** Given complete rules and a tiny action space, full enumeration wins. Checking three random proposals also improves on a single random plan. This comparison changes both the number of proposals and the selection method.

**Start selection.** Before checking, 7B picked A in all 96 three-proposal decisions across direct, whitespace, fixed and adaptive conditions. These decisions cover the same 24 episodes, and five adaptive decisions reused fixed completions. The 1.5B model also picked A in all 24 direct three-proposal decisions. A was optimal in 13 episodes, so always choosing A fully explains both models’ 13/24 direct start scores. The rise to 18/24 for checked 7B reflects the verifier’s choices among the model’s proposals. The model’s own start selection showed no such gain.

**Model contribution.** With the same checker, three direct 7B proposals yielded 4 passes against 2.67 expected from random proposals. The 1.5B direct proposals yielded zero. With no checking, increasing the direct proposal budget changed 7B from 1 to 2 and 1.5B from 3 to 0. Changing model size or breadth did not consistently help.

**Combined contribution.** On 7B, the checker recovered episodes 9 and 23 from direct proposals. It recovered none from the adaptive proposals. The adaptive combination finished below matched whitespace plus checking (2 versus 4). The study gives no evidence that the selector reliably added value. No attempt was made to optimize the prompts after observing these outcomes.

## Paired full-policy outcomes

| Reference → alternative | Both | Reference only | Alternative only | Neither | Exact two-sided p |
|---|---:|---:|---:|---:|---:|
| 7B direct three → adaptive checked (primary) | 1 | 1 | 1 | 21 | 1.00 |
| 1.5B direct three → adaptive checked | 0 | 0 | 1 | 23 | 1.00 |
| 7B direct three → direct checked | 2 | 0 | 2 | 20 | 0.50 |
| 7B matched whitespace checked → adaptive checked | 2 | 2 | 0 | 20 | 0.50 |
| 7B fixed ledger checked → adaptive checked | 2 | 1 | 0 | 21 | 1.00 |

Only the first contrast was primary. The sample is too small to establish equivalence or a general benefit. The exploratory comparisons are unadjusted. All per-domain breakdowns, paired comparisons, regrets and action traces are in [results.json](results.json).

## Where the systems disagree

- **Episode 6, ferry.** Direct selected AYZ. Its start was right but both responses were wrong. The adaptive system selected the winning AXY.
- **Episode 8, ferry.** Direct chose the winning AYZ. The adaptive system selected AXY and missed both responses. The gain in episode 6 did not survive this reversal.
- **Episode 23, festival.** Direct selected AXY. The checker selected BZY from the same three proposals and solved the episode. The adaptive checker selected BXY, which failed under P.
- **Episode 22, festival.** Both primary systems selected AXY and passed.

## Cost and tool choices

| Local checkpoint | L ledger | A forecast | B forecast | C forecast | Actual calls | Prompt tokens | Generated tokens |
|---|---:|---:|---:|---:|---:|---:|---:|
| Qwen2.5 1.5B Q4_K_M | 13 | 0 | 0 | 11 | 179 | 52,353 | 800 |
| Qwen2.5 7B Q4_K_M | 5 | 2 | 0 | 17 | 187 | 55,047 | 872 |

The 7B policy requested C on 17/24 episodes and never requested B. Selection varied but may reflect position bias. A shared selector call per episode and checkpoint consumed 5,816 input tokens and 24 output tokens per model across the trial. The fixed and adaptive wide inputs coincided on each L choice, saving 18 duplicate calls. Token totals refer to requests including cached prefixes. All 366 call inputs were reconstructed and checked against the pinned vocabularies. The local CPU runs used no paid inference.

The next experiment should test randomized labels and proposal order on a fresh draw. The current results cannot distinguish a positional preference from a response to the evidence.
