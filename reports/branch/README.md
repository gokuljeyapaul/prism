# Does partial evidence assistance improve planning?

**No gain appeared in this trial.** Qwen2.5 7B solved seven of 24 episodes directly and four with intermediate balances. The smaller model also solved fewer with balances. The symbolic planner solved all 24. This result limits what we can infer from PRISM's earlier recommendation-based benchmark.

[Try the challenge under Benchmarks](https://gokuljeyapaul.github.io/prism/) · [Frozen protocol](PROTOCOL.md) · [Methods and reproduction](METHOD.md) · [Scores and actions](results.json) · [1.5B log](small.jsonl) · [7B log](large.jsonl)

## Same cases, different decisions

Each column counts passes. The first decision must maximize the worst score achievable with optimal recovery. The second must be optimal in the state the agent actually reached. **Both** is the primary measure. The last two columns divide that measure by task.

| Policy | Plan /24 | Finish /24 | Both /24 | Mural /12 | Console /12 |
|---|---:|---:|---:|---:|---:|
| Uniform play, exact expectation | 8 | 10.167 | 3.333 | 1.333 | 2 |
| Symbolic greedy | 19 | 24 | 19 | 11 | 8 |
| Symbolic lookahead | 24 | 24 | 24 | 12 | 12 |
| Qwen2.5 1.5B direct | 15 | 8 | 4 | 4 | 0 |
| Qwen2.5 1.5B + partial PRISM | 10 | 8 | 2 | 2 | 0 |
| Qwen2.5 7B direct | 13 | 13 | 7 | 2 | 5 |
| Qwen2.5 7B + partial PRISM | 12 | 10 | 4 | 0 | 4 |

The frozen simulator, sampling procedure, inference prompts and judge are in [4d95f83](https://github.com/gokuljeyapaul/prism/commit/4d95f8388546b3d0443223fbf06e42ce5d124b67). Its commit-derived nonce selected two sets of 12 fresh, contingent episodes. The task families were designed here. The holdout covers instances, with new rules relative to development, and is now public. The symbolic lookahead control was specified in advance and implemented after the freeze. All 192 local model calls used the same action-only decoding protocol. Each model receives one visible observation per turn. The assisted prompt appends arithmetic without giving a recommendation. Both possible shocks are visible up front. The realized shock stays hidden until commitment.

In v1 each turn presents a fresh, unordered snapshot. Retained events may change order on turn two. At the best start, no move is optimal for both shocks in any episode. A fixed move still matches the best worst-case score in 8 of 12 mural episodes and 0 of 12 console episodes. Matching that guarantee can fall short of a Finish pass on the realized branch.

## What contributed?

- **Symbolic planning.** Greedy earned 19 successes against 3.33 expected under uniform play. Planning for the follow-up added five successes over greedy. Lookahead has explicit knowledge of the public objective and transition rules. This is an intentionally strong specialized control.
- **Model choice.** Moving from 1.5B to 7B added three direct successes and two assisted successes overall. Direct 7B actually made two fewer optimal starts but five more optimal finishes. A change of checkpoint is a proxy for capability. The test cannot isolate internal reasoning.
- **Combination.** Adding partial PRISM cost the smaller model two net successes and the larger model three. The observed change in aid effect across sizes was −1/24 (−4.17 percentage points). Assisted 7B trailed greedy by 15 and lookahead by 20. The combination supplies balances only, so this comparison does not measure adding an LLM on top of a full planner.

| Reference → alternative | Both pass | Reference only | Alternative only | Neither | Change in pass rate |
|---|---:|---:|---:|---:|---:|
| 1.5B direct → assisted | 2 | 2 | 0 | 20 | −8.33 pp |
| 7B direct → assisted | 4 | 3 | 0 | 17 | −12.50 pp |
| Direct 1.5B → 7B | 1 | 3 | 6 | 14 | +12.50 pp |
| Assisted 1.5B → 7B | 0 | 2 | 4 | 18 | +8.33 pp |
| Greedy → assisted 7B | 3 | 16 | 1 | 4 | −62.50 pp |
| Lookahead → assisted 7B | 4 | 20 | 0 | 0 | −83.33 pp |

Only three paired 7B outcomes differed between direct and assisted play (exact two-sided p = 0.25). For 1.5B, two differed (p = 0.50). These samples are too small to establish that balances systematically hurt. Differences in prompt length, the single-letter interface and the selected contingency requirement also limit generalization. Only two of the 12 console episodes realized shock P. All policies saw the same draws.

## Inspect a disagreement

- Episode 10, mural. Both 7B policies committed to A. Direct chose Z for 231. With balances the model chose Y for 216. The loss happened at the final move.
- Episode 11, mural. The assisted model chose A and then the best move available there. That recovery could not repair the initial commitment. Direct chose B and passed both decisions.
- Episode 18, console. Assisted 7B beat greedy with A → Y. Direct 7B made the same choice, so this case gives no evidence that the aid caused the success.

The next experiment should freeze new cases and compare short arithmetic aids with a length-matched control and a reasoning budget that allows intermediate work. Reusing these now-public cases would measure regression, not independent replication.
