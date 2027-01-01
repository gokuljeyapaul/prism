# HackOrbit follow-up

Eleven named scenarios add 30 stages to the demo. This exploratory trial is reported separately from the [65-episode trial](RESULTS.md). The same local Qwen2.5 1.5B Q4_K_M model answered once per mode and stage with prompt v2, seed 42, temperature 0, a JSON grammar and a 192-token completion limit. All modes received the same stage observations. Prompted adds a checklist. PRISM adds deterministic evidence checks and a suggested answer. The standalone engine uses zero calls. The judge checks structured decisions. The memory renderer uses permitted source selections and discards model prose.

| Strict passes | Direct | Prompted | PRISM + model | Engine alone |
|---|---:|---:|---:|---:|
| Print shop | 0/20 | 0/20 | 20/20 | 20/20 |
| Consent | 3/9 | 3/9 | 9/9 | 9/9 |
| Narrowed clock offset | 0/1 | 0/1 | 1/1 | 1/1 |
| Supplement | 3/30 | 3/30 | 30/30 | 30/30 |
| Published trial | 1/174 | 0/174 | 169/174 | 174/174 |

Of 90 new calls, Direct and PRISM both passed on 3 paired stages. PRISM alone passed on 27. Direct alone passed on zero and neither passed on zero. Every augmented decision matched the engine on scored fields. The original 522 calls were re-audited. Both passed on 1 stage, PRISM alone on 168, Direct alone on zero and neither on 5. The five failures were unsupported sources (memory 1008 stage 2 and 2001 stages 1–2) and wrong identities (camera 1008 stages 1–2). These results provide no evidence that adding the language model improves the standalone engine.

## What changed

- Seven shop timelines include cancellation races, silence, a paraphrase, a stop order and renewed approval. Direct and Prompted each chose the wrong action on 8/20 stages and displayed false certainty on 14/20 stages. Errors overlap. PRISM had zero of each. This small hand-labeled vocabulary cannot demonstrate general language understanding.
- Three role-specific runs cover consent, withdrawal and a new clipping. A separate deterministic test at withdrawal examines two restricted fields on each of three mixed descendants (caption, Spanish audio, cache) for two public uses. The name-only filter would expose 12/12 restricted field instances. Provenance would expose 0/12, retain all 6/6 independently supported departures and preserve all 9/9 field instances for private research. These are correlated symbolic access checks on fictional records. The source gives no literal explanation of the ribbons.
- The narrowed camera case tests whether a range of offsets can still yield one identity. The four stills are for human inspection only.
- The water ledger and GPU draft calendar use the original observations. No new model calls were counted for those exercises. Deterministic delegates vote on offers and respond to changes without sending private notes. Their interaction is separate from the single model call per mode. The independent scheduling judge enumerates alternatives.

The tasks were designed and inspected during development. Later observations are fixed, stages are correlated and no blind generalization or privacy guarantee follows. A next experiment should hold out new language and agent policies and compare them with the engine on action-dependent trajectories.

Run `python -m prism.hackorbit` to recheck the [responses](supplement.jsonl). See the [CSV](supplement.csv), [summary](supplement.json) and [reproduction steps](../README.md).

Review clarified the diagnostic labels for eight memory responses. Selecting an available but less preferred source is now distinguished from unsupported evidence. All recorded answers, prompts, gold decisions and pass counts are unchanged.
