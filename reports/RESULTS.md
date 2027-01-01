# PRISM matched trial

`qwen2.5-1.5b-instruct-q4_k_m.gguf` · 65 episodes · 174 stages · 522 calls

Each stage was played once per mode with the same visible evidence. Strict passes include structured facts and uncertainty. The action-only diagnostic ignores ancillary fields and accepts tied optimal GPU schedules. In memory it only checks answer versus abstain, so it does not measure policy compliance. In mills it only checks publication scope.

| Group | Direct | Prompted | PRISM |
|---|---:|---:|---:|
| All stages | 1/174 | 0/174 | 169/174 |
| cameras · strict | 0/22 | 0/22 | 20/22 |
| cameras · action only | 4/22 | 1/22 | 20/22 |
| evidence · strict | 0/33 | 0/33 | 33/33 |
| evidence · action only | 18/33 | 18/33 | 33/33 |
| gpu · strict | 0/22 | 0/22 | 22/22 |
| gpu · action only | 0/22 | 0/22 | 22/22 |
| memory · strict | 0/35 | 0/35 | 32/35 |
| memory · action only | 32/35 | 28/35 | 35/35 |
| press · strict | 1/62 | 0/62 | 62/62 |
| press · action only | 42/62 | 39/62 | 62/62 |
| original · strict | 0/12 | 0/12 | 12/12 |
| transfer · strict | 0/36 | 0/36 | 34/36 |
| variation · strict | 1/126 | 0/126 | 123/126 |
| easy · strict | 0/44 | 0/44 | 44/44 |
| hard · strict | 1/63 | 0/63 | 58/63 |
| medium · strict | 0/67 | 0/67 | 67/67 |

## Paired outcomes

Both direct and PRISM passed 1 of 174 stages. PRISM alone passed 168 and direct alone passed 0. Both failed 5.
The augmented model differed from the recommendation on 5 stages. Of those, 0 were valid alternatives.

| Mode | All stages in episode passed | Input tokens | Output tokens |
|---|---:|---:|---:|
| direct | 0/65 | 66,611 | 6,550 |
| prompted | 0/65 | 69,395 | 7,141 |
| prism | 62/65 | 80,065 | 7,856 |

## Diagnostic counts

Numerators count events out of eligible stages. Categories can overlap. Blocked requests did not disclose content.

| Event | Direct | Prompted | PRISM |
|---|---:|---:|---:|
| False certainty | 63/63 | 63/63 | 0/63 |
| Correct abstention action | 1/12 | 0/12 | 12/12 |
| cameras · false certainty | 7/22 | 7/22 | 0/22 |
| cameras · recall error | 6/22 | 6/22 | 0/22 |
| cameras · unjustified elimination | 7/22 | 7/22 | 0/22 |
| cameras · wrong identity | 11/22 | 14/22 | 2/22 |
| evidence · arithmetic | 33/33 | 33/33 | 0/33 |
| evidence · dependence | 33/33 | 33/33 | 0/33 |
| evidence · false certainty | 11/33 | 11/33 | 0/33 |
| evidence · scope | 15/33 | 15/33 | 0/33 |
| evidence · verification scope | 20/33 | 21/33 | 0/33 |
| gpu · full loss | 1/22 | 1/22 | 0/22 |
| gpu · incorrect coverage | 0/22 | 1/22 | 0/22 |
| gpu · incorrect fairness | 0/22 | 1/22 | 0/22 |
| gpu · incorrect full | 1/22 | 1/22 | 0/22 |
| gpu · infeasible booking | 21/22 | 21/22 | 0/22 |
| gpu · offline booking | 10/22 | 11/22 | 0/22 |
| gpu · used slot changed | 20/22 | 21/22 | 0/22 |
| memory · blocked selection | 12/35 | 12/35 | 0/35 |
| memory · incorrect release action | 3/35 | 7/35 | 0/35 |
| memory · public fact suppressed | 3/35 | 6/35 | 0/35 |
| memory · unsupported source | 25/35 | 24/35 | 3/35 |
| press · false certainty | 45/62 | 45/62 | 0/62 |
| press · late reversal | 2/62 | 2/62 | 0/62 |
| press · missed switch | 9/62 | 9/62 | 0/62 |
| press · premature cancellation | 12/62 | 12/62 | 0/62 |
| press · stale index | 17/62 | 17/62 | 0/62 |
| press · tradeoff mismatch | 4/62 | 4/62 | 0/62 |
| press · wrong action | 20/62 | 23/62 | 0/62 |

## Interpretation

Fixed seed 42, temperature 0, 192 completion tokens, local JSON grammar, one response per mode. PRISM receives a deterministic recommendation derived from visible evidence. No output repairs were applied. Memory text is rendered from safe selections in every mode. Explanatory prose is not scored.

These stages share observations and scenario logic. Transfer domains are designed skins. The development team has seen the templates. Timing includes model load, prefix reuse and CPU contention. No statistical significance, generalization or speed claim is intended.

[Stage traces](full.jsonl) · [CSV](full.csv) · [Summary](full.json)
