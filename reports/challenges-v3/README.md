# PRISM Challenges v3 · Same plans, different choices

[Try the replay](https://gokuljeyapaul.github.io/prism/#challenges-v3) · [Raw prompts and answers](run.jsonl) · [Derived scores](results.json)

**Try episode 2.** The ferry dispatcher has to choose a capacity before the bookings arrive. The model initially picks Plan 3 in the first ranking layout. Click **Change letters** once. The model now picks Plan 2, which passes. The boats, the bookings and all three proposed responses are unchanged. The checker also picks Plan 2. In episode 1 the best policy is absent, so even the checker fails.

**0 of 12** cases kept the same plan across all nine layouts. The selected plan changed in **15/36** groups when only the labels varied and **28/36** when only the order varied.

| Cases | Stable | Changes with letters | Changes with order | Original passes | Plurality passes | Checker passes | Full search passes |
|---|---:|---:|---:|---:|---:|---:|---:|
| Ferry | 0/6 | 8/18 | 17/18 | 1/6 | 1/6 | 3/6 | 6/6 |
| Festival | 0/6 | 7/18 | 11/18 | 2/6 | 2/6 | 2/6 | 6/6 |
| Both | 0/12 | 15/36 | 28/36 | 3/12 | 3/12 | 5/12 | 12/12 |

During generation the model chose A in 12/12 episodes. Across 108 re-ranking calls, 25 choices passed. It selected letters A, B and C 31, 35, 42 times respectively. It picked the first, second and third rows 21, 48, 39 times respectively. The vote tied in 0/12 cases.

- Both original and checker passed in episodes 4, 8, 9.
- The checker corrected the original choice in episodes 2, 6.
- Both failed in episodes 1, 3, 5, 7, 10, 11, 12.

## What we varied

In [v2](../branch-v2/README.md), the 7B model chose A every time it generated three plans. Was it attached to the plan, its label or its position? To isolate the last two effects during **re-ranking**, we froze the [protocol](PROTOCOL.md) and [runner](https://github.com/gokuljeyapaul/prism/tree/f9dff49bfb087c0b8ff49e0bbb5e974d3fd34181) before drawing 12 new episodes. The first 15 hexadecimal digits of the commit supply the sampling nonce. Each domain has three P and three Q realizations. These are new seeds from the [same generators](../branch-v2/METHOD.md).

1. Local Qwen2.5 7B Instruct Q4_K_M generates one plan per start and its preferred start. In the raw data, AYZ means start A, respond to P with Y and to Q with Z.
2. We rename starts A/B/C to 1/2/3, including in the evidence. The same model receives the three fixed proposals in nine independent prompts per episode. Each plan occupies each possible combination of option letter and row once. We randomly seed two cyclic rotations and shuffle the nine prompts. No verdict, realized shock or previous pick is supplied.
3. We decode the chosen letter back to the plan. To measure label effects we hold row order fixed and compare all three labelings. Any change counts once per group. We reverse the roles to measure row effects. Each comparison has 12 × 3 groups. They overlap and share the same 12 cases.
4. A pass requires the unique best start by worst-case score and the optimal move for each possible event. The plurality picks the plan with the most votes, counting tied episodes as failures. The checker ranks the original three proposals by minimum score, then sum, then original order. Full search tries all 27 policies. The independent judge verifies both responses.

The 12 generation and 108 ranking calls used greedy decoding, seed 42 and repeat penalty 1. Generation uses the v2 wide grammar. Ranking requires a single letter. These tasks differ in format, so the diagnostic cannot establish why generation favored A. Results are descriptive for this model and these cases. They do not establish improved general reasoning. The checker cannot recover a missing proposal, and exhaustive search assumes known task rules.

## Replay and reproduce

From the repository root with Python 3.12, verify the saved questions, layouts, choices, grades and site without weights.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
pytest -q
python -m prism.v3_report > /tmp/replayed.json
diff -u reports/challenges-v3/results.json /tmp/replayed.json
python -m http.server 8000 --bind 127.0.0.1 --directory docs
```

Open [local replay](http://127.0.0.1:8000/#challenges-v3). For the optional token audit and new local inference, follow the [local setup](../branch/METHOD.md#reproduce) for the local extra and **only the two 7B shards**. From the same activated environment run the following.

```bash
python -m prism.v3_report --models .models > /tmp/audited.json
diff -u reports/challenges-v3/results.json /tmp/audited.json
out=$(mktemp -d)
python -m prism.v3_run 1125336174126204864 "$out/run.jsonl"
python -m prism.v3_report --log "$out/run.jsonl" > "$out/results.json"
```

The token audit checks checkpoint hashes, prompt lengths and input token digests. It cannot authenticate arbitrary saved model outputs. Different hardware and builds can change greedy outputs. The report accepts only the frozen cohort. To regenerate the browser asset from the committed log, use `python -m prism.v3_report --write-site`.
