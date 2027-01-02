# How the PRISM Challenges track works

A one-step model can win the historical comparison by repeating the checked recommendation. Here, each decision is a new inference call. A correct first move may still end in failure. Try **Benchmarks → PRISM Challenges v1** in [PRISM Arena](https://gokuljeyapaul.github.io/prism/).

## One decision changes the next

A, B and C offer different starting pairs. One offer has a withdrawn value and a copy that can arrive out of order. Commit to a start before learning which shock occurs. Only that start survives. Shock P reduces the first coordinate and Q reduces the second. A single move X, Y or Z can then adjust the remaining resources. The console also locks a different control for each starting choice. The world applies the selected adjustment and terminates.

| Setting | Objective | Structural change |
|---|---|---|
| Development kits | Maximize the smaller resource | No trade-offs or locks |
| Mural | Maximize rectangular area | Exchanging dimensions has costs and the payoff is multiplicative |
| Console | Minimize total absolute deviation from (12, 12) | Excess hurts as much as shortage and the starting choice removes a later option |

The [frozen protocol](PROTOCOL.md) selects cases where each possible shock demands a different optimal response for the robust start. In each trial both models and both methods face the same offers, corrections, menu rules and realized shock. If their first actions differ, they see different second observations. The simulator reconstructs the visible state from the surviving source and the shock. The stored pair is checked against this reconstruction. Only the legal actions constrain decoding.

PRISM Challenges v1 builds each turn as a fresh, unordered snapshot. On turn two the simulator reapplies the episode’s permutation to the reduced list of offer events. Retained events can therefore appear in a different order. Source identifiers and explicit replacement links determine which value is current. Display order carries no timing information.

## Evidence boundary

| Arm | What makes the decision |
|---|---|
| Uniform | Exact expectation over legal actions at each turn. No LLM calls |
| Greedy | PRISM resolves evidence and ranks immediate worst-case scores, ignoring the value of the second move until it arrives |
| Lookahead | PRISM uses the same facts and visible lock rules to maximize the worst score after optimal recourse |
| Direct | Local Qwen receives rules, raw evidence, and a grammar for one legal letter |
| Partial PRISM | Same model and decoding, same raw evidence for a given state, plus corrected balances after each possible shock. The model must still evaluate the available moves and plan |

The original five adapters are never invoked. The existing core supplies snapshots, supersession, provenance and candidate selection. A shared pair ledger, objective functions and generic policies were added for this environment. This tests transfer of those mechanisms across a common representation. It does not show that PRISM can invent a representation or objective for an arbitrary new domain. Neither symbolic policy supplies candidates, predicted rewards, rationales or actions to the LLM. The policies and LLM can be run independently.

The separate judge enumerates contingent strategies, including both potential shocks. For each start it compares the worst final scores of all legal response pairs. A planning pass means choosing the start with the highest guarantee. A finish pass means reaching the highest score on the realized branch of the chosen start. All tied finishes count. A success requires both. An agent cannot offset an unwise commitment with a lucky shock. Regret is the shortfall on each criterion in that task's own units. Raw areas and console errors should never be averaged together.

At the best start in all 24 episodes, the sets of optimal moves for P and Q are disjoint. That distinction matters for Finish. It does not always make adaptation necessary to secure the best worst-case score. To check, take each legal move’s lower score across P and Q, then compare the largest of those lower scores with the guarantee from choosing separately after each shock. A fixed move matches the guarantee in 8 of 12 mural episodes and 0 of 12 console episodes. It can give up points under the easier shock while still meeting the guarantee.

## Interpretation

Compare each model with and without balances to measure the observed contribution of the aid. Compare 7B with 1.5B at fixed aid to measure the effect of changing checkpoints. Compare the two symbolic arms to isolate the value of planning in this rule system. Compare combined against each symbolic control to see whether either control benefits from being replaced by an assisted LLM. These policies are alternatives. The combined arm receives the ledger only, not either policy's output.

The two model sizes and two aid settings form a crossed experiment. A difference in aid effects is descriptive, not evidence of cognitive synergy. The constrained output tests decisions without a written scratchpad. It cannot identify reasoning inside a model. Additional input length and formatting are part of the treatment. The small sample, known rules and one realized shock per case limit inference. Episode-level exact two-sided paired sign tests in results.json use discordant successes only, with no multiple-comparison correction. Treat them as exploratory. No domain held out by an external author was available.

## Registering a compatible track

After the v1 freeze, the runner gained a registry lookup and an optional `--track` selector. The default `branch-v1` still uses the frozen simulator, held-out generator, prompts, scoring functions and log format. The original logs predate this wiring change. Replay checks both arms against those logs. This registry is separate from the historical 65-episode dataset.

Use `register("my-track", Track(factory, generate, score, guarantees))` from `prism.branch_registry` before invoking the runner, report or site in each process. The factory creates a fresh two-turn world for a Trial. The generator takes the protocol nonce and yields deterministic (seed, Trial) transfer cases at contingent difficulty. Keep the PRISM Challenges observation, objective, menu and verdict formats, including equal numbers of legal finishes per start. The independent scorer takes a Trial and action string. The site also needs the judge’s per-start guarantees for a Trial.

Select `--track my-track` in the registered runner and use `render(report(folder, track="my-track"))` for the site data. Other tracks carry their name in each log row and report and receive no v1 freeze attribution. See [the registration test](../../tests/test_branch_registry.py) for an example with simulated decisions.

## Reproduce

From the repository root, Python 3.11 or 3.12, with a C++ toolchain for local inference, run the following. Verification and the static site work without model weights.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
pytest -q
python -m prism.branch_report > /tmp/branch-check.json
diff -u reports/branch/results.json /tmp/branch-check.json
python -m http.server 8000 --bind 127.0.0.1 --directory docs
```

Open http://127.0.0.1:8000/ and select Benchmarks. To repeat inference locally with the pinned Q4_K_M weights, use a fresh output directory. Both GGUF shards must be adjacent. The runner verifies the SHA-256 digests before loading and never calls a hosted inference provider.

```bash
python -m pip install -e '.[local]'
mkdir -p .models
curl -fL https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/main/qwen2.5-1.5b-instruct-q4_k_m.gguf -o .models/qwen2.5-1.5b-instruct-q4_k_m.gguf
for part in 00001 00002; do
  file="qwen2.5-7b-instruct-q4_k_m-${part}-of-00002.gguf"
  curl -fL "https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-GGUF/resolve/main/$file" -o ".models/$file"
done
out=$(mktemp -d)
python -m prism.branch_run 1.5B 349415464630512445 "$out/small.jsonl"
python -m prism.branch_run 7B 349415464630512445 "$out/large.jsonl"
python -c 'import json,sys,pathlib; from prism.branch_report import report; print(json.dumps(report(pathlib.Path(sys.argv[1])),indent=2))' "$out" > "$out/results.json"
```

The run uses llama-cpp-python 0.3.16, 4 threads, 4096-token context, temperature 0 and seed 42. The only accepted output is one legal action letter. The three-token budget allows termination. Each call provides a full independent chat and llama.cpp may cache identical prompt prefixes. Hardware and builds may affect greedy decisions. The report replays recorded choices, reconstructs prompts and states, recomputes the verdicts and checks complete case alignment. It cannot authenticate the model that produced an arbitrary external file. To regenerate the static human exercise from the committed logs, run `python -m prism.branch_site`. The static exercise contains post-run verdicts and is never read by inference.
