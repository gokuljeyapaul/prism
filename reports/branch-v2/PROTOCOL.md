# Branch v2 · Frozen before sampling

The primary question is whether Qwen2.5 7B with an adaptive tool and symbolic verification solves more complete contingent policies than the same model generating three proposals and selecting one directly. Repeat with 1.5B. A decrease is a valid result. Do not tune prompts, filter episodes by performance, retry an answer or replace a model. Stop on inference failure. Keep v1 as a separate regression benchmark.

## Draw and independence

Use the first 15 hexadecimal digits of the commit containing this protocol as the integer nonce. In order, take 12 qualifying transit and 12 qualifying festival draws using v2_judge.sample. Each family gets six realized shocks P and six Q, randomly ordered in advance. Seeds are above 2^40 and development used 0–999. Exclude duplicate seeds and starting triples. Keep only six distinct post-shock states, one optimal robust start, unique optimal moves under both shocks at that start and a strict loss in guaranteed score if forced to repeat the same move under both shocks.

Two separate AI agents authored the task mechanics, generators, public rules and independent payoff implementations, one per family, under instructions to avoid model policies, other domains and held-out data. They shared a three-start, two-shock, three-move interface. This is independent implementation under a common design, not external human validation. The integrator could see the public rules before freezing. The holdout is the new sample. No per-domain model instructions beyond the supplied rules. One development inference used transit seed 0 for a formatting check.

## Decisions

At each episode, a model specifies a policy before the realized shock is disclosed. A policy like AYZ commits to A, takes Y for P and Z for Q. The simulator applies the start, reveals the shock and state, then executes that policy’s prescribed move. Both counterfactuals are also independently judged. This is contingent planning rather than a second model call after the shock.

- Short budget generates a single contingent proposal in up to five tokens. Wide budget generates one per start in A/B/C order and selects a preferred start in up to 15 tokens. Both use grammar constraints. These measure explicit search breadth and response format together, not private reasoning or unrestricted scratch work.
- Direct uses raw evidence. Sham adds a 96-token whitespace slot. Fixed uses that slot for six reconciled balances. Adaptive lets the same model choose L (fixed ledger) or A/B/C (six hypothetical final pairs for one start). No scores or rankings enter the prompt. Fill leftover slot positions with the same space token ID. Match prompt token counts within budget across sham and assisted calls. A selector call (up to three generated tokens) is shared across adaptive budgets. Identical adaptive and fixed wide requests reuse the exact completion. Count the selector separately from the matched planning inputs.
- Run short and wide for direct, sham and adaptive. Fixed is wide only. For every wide set compare the model's pick against the verifier's pick from exactly those three proposals. The verifier ranks by minimum simulated utility, then sum, then earliest proposal. It cannot add or repair a proposal or consult the independent judge.
- Use pinned Qwen2.5 Instruct Q4_K_M checkpoints from branch_run.MODELS via llama-cpp-python 0.3.16 with temperature 0, repeat penalty 1, seed 42, context 4096 and four CPU threads. Preserve raw prompt parts, token input digests, completions, tool choices, simulated scores and trajectories.

## Scoring and attribution

Primary episode success requires the unique maximin start and an optimal response to **each** shock. Report start accuracy, success on the realized branch and full success. Regret is the optimal guaranteed value less the submitted plan's guarantee. Do not aggregate raw utilities or regret across unlike units.

Use exact uniform play over all 27 plans, uniform random proposals (one of nine per start, all 729 triples) with the same verifier, and full symbolic search over the 27 plans as controls. No random proposal is an LLM call. Compare model versus random proposals under identical verification, wide versus short, sham versus direct, fixed versus sham, adaptive versus fixed, and verified versus self-selected on the same proposals. Report paired wins, losses, ties and exact two-sided discordant-pair tests for model contrasts. One primary contrast as above. All other comparisons are exploratory. Avoid causal claims about internal reasoning, model pretraining or generalization outside these families.
