# PRISM · Can the model select its tools?

**The predeclared across-domain criterion was not met.** Adaptive checking solved 7/18, beating checked direct proposals by one beacon problem in aggregate and tying on the other domains. Its three wins and two losses against checked direct are consistent with chance. No primary contrast met the corrected threshold. A fixed gain-and-cost pair achieved 8/18, the best observed fixed result, selected here after comparison.

**The main limitation was the proposals.** Even picking the best tool pair in hindsight could only rescue two more cases. In nine problems every tool pair missed the winning option. Checking raised the adaptive first-choice score from 1/18 to 7/18. No evidence here attributes that improvement to choosing tools well.

**Exploratory observation.** All 18 adaptive pairs included option F. The gain and cost prompts used the column heading “A-F” and the router also used F as a tool code. The fixed display order, wording and constrained decoding are potential confounds. To test this, freeze a follow-up using independent option aliases and shuffled rows, compare against equal-budget proposal diversification, and hold out new task formats.

[Protocol](PROTOCOL.md) · [All 90 calls](run.jsonl) · [Derived results](results.json)

Qwen2.5 14B Instruct generated an ordered pair of options from six. The unassisted model sees the rules and raw inputs. The bounded checker chooses the highest net value among feasible proposals, preserving order in ties. If neither option is feasible it abstains and fails. All methods face the same tasks. The separate judge uses strip geometry, set operations or repeated subtraction to recompute the winner.

The router sees the original question and chooses a pair of tools. F checks feasibility, G computes gains and C computes costs. Each planning prompt receives at most two of these three columns. It never receives a ranking or recommendation. The adaptive arm shares its response with the corresponding fixed arm. Thus adaptivity adds a selection call but no additional proposal opportunity. All columns are computed for the experiment. The direct model has a shorter prompt.

## Correct choices

| Method | Garden | Beacons | Runes | All |
|---|---:|---:|---:|---:|
| Unaided, first choice | 0/6 | 1/6 | 1/6 | 2/18 |
| Unaided, checked | 3/6 | 1/6 | 2/6 | 6/18 |
| Feasibility + gain, first choice | 0/6 | 1/6 | 1/6 | 2/18 |
| Feasibility + gain, checked | 3/6 | 2/6 | 1/6 | 6/18 |
| Feasibility + cost, first choice | 0/6 | 1/6 | 1/6 | 2/18 |
| Feasibility + cost, checked | 3/6 | 1/6 | 1/6 | 5/18 |
| Gain + cost, first choice | 0/6 | 1/6 | 1/6 | 2/18 |
| Gain + cost, checked | 3/6 | 2/6 | 3/6 | 8/18 |
| Model-selected pair, first choice | 0/6 | 0/6 | 1/6 | 1/18 |
| Model-selected pair, checked | 3/6 | 2/6 | 2/6 | 7/18 |
| Best checked pair in hindsight | 3/6 | 3/6 | 3/6 | 9/18 |
| Exhaustive symbolic search | 6/6 | 6/6 | 6/6 | 18/18 |

Uniformly sampling two distinct proposals and checking them succeeds for 90 of 270 possible case–pair combinations, equivalent to 6/18 in expectation. Full search tries all six options. The hindsight row counts cases where at least one of the three tool pairs would have worked. Neither is an achievable improvement claim for the router.

## Paired comparison with adaptive checking

| Other method | Both pass | Adaptive only | Other only | Both fail | Two-sided p |
|---|---:|---:|---:|---:|---:|
| Unaided | 1 | 6 | 1 | 10 | 0.12500 |
| Checked direct | 4 | 3 | 2 | 9 | 1.00000 |
| Checked fixed FG | 6 | 1 | 0 | 11 | 1.00000 |

The exact paired sign tests use only discordant cases. The Bonferroni threshold is 0.01667. With just six problems per domain and shared rules, treat these as exploratory even if significant.

## What the model selected

- Garden · FG 3/6, FC 3/6, GC 0/6
- Beacons · FG 4/6, FC 1/6, GC 1/6
- Runes · FG 1/6, FC 3/6, GC 2/6
- All · FG 8/18, FC 7/18, GC 3/18

## Limitations

The first freeze ead17d3 preceded separate AI authors drafting three new public tasks from a common interface and assigned themes. The interface is familiar even though the domains and seeds are new. The second freeze 02eff9ca2888ce6831d0036fc96c94ad2ccf9a85 preceded sampling. The solver never reads the answer key. Similar problems may have appeared in pretraining. The public calculators are domain-specific, and the selector makes one decision before seeing their results. This does not evaluate arbitrary problems, multi-step tool use or a model’s internal reasoning. Because both design and model differ from v2, differences across studies cannot be attributed to model size.

## Reproduce

Use Python 3.12 from the project root. Model-free checks work with the recorded file.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
pytest -q
python -m prism.transfer_report > /tmp/transfer-replay.json
diff -u reports/transfer/results.json /tmp/transfer-replay.json
```

For optional local inference with a C++ toolchain and about 9 GB of weights, use the following. The runner verifies the three SHA-256 digests. Hardware and builds may affect greedy decisions. The vocabulary audit verifies the token inputs and cannot authenticate arbitrary output files.

```bash
python -m pip install -e '.[local]'
mkdir -p .models
for i in 00001 00002 00003; do
  f="qwen2.5-14b-instruct-q4_k_m-${i}-of-00003.gguf"
  curl -fL "https://huggingface.co/Qwen/Qwen2.5-14B-Instruct-GGUF/resolve/b466e1f8c07172155743e8e1307507d8a4f91fbd/$f" -o ".models/$f"
done
python -m prism.transfer_report --models .models > /tmp/tokens.json
diff -u reports/transfer/results.json /tmp/tokens.json
out=$(mktemp -d)
python -m prism.transfer_run 02eff9ca2888ce6831d0036fc96c94ad2ccf9a85 "$out/run.jsonl"
python -m prism.transfer_report --log "$out/run.jsonl" > "$out/results.json"
```
