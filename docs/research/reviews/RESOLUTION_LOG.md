# Publication review record

Five independent XHigh reviewers inspected the uncommitted main candidate based on 068c1d0, including the historical transfer commits through 0903746. Their findings refer to the initial text and line numbers. Duplicate observations are grouped below. Remediation used separate medium-effort agents and additional reproducibility checks. The frozen records and original sample definitions are unchanged.

## Scientific and methodological corrections

| Findings | Change | Verification |
|---|---|---|
| [A1](SCIENTIFIC_REVIEW.md) | The paper states a retrospective hypothesis, distinguishes it from prospective protocol contrasts and limits the claim about unstructured input. | Compare the hypothesis and design with the structured baseline in `prism/model.py`. |
| A2, [B4](ARCHITECTURE_REVIEW.md), [C2](METHODOLOGY_REVIEW.md) | Distinguish public metadata and permitted content, blocked selections and unsupported fields. Correct print timing in the matrix. | The primary logs show 12 stages with blocked selections per baseline, none with full assistance and three unsupported assisted responses. Check `test_observed_dependencies`. |
| A3, C6 | Separate the selector's tool code from the option letter, accounting for reused completions. | Option F occurs in 14/18 direct pairs and 54/54 aided pairs. Replays of adaptive responses add no independent pairs. |
| A4 | The LLM guide permits stage-weighted summaries under a common protocol and warns against pooling incompatible endpoints. | Compare with the strict and action-only rows of the paper. |
| A5, C4 | Attach the engine advantage to the matched trial. | Engine versus assisted was 174 versus 169 in that trial. The supplement tied at 30. |
| B1 | Describe the camera witness shortcut in the map and limitations. | The opposite of the guess matches all 15 determinate stages. The other seven require abstention. The check in `tests/test_publication.py` reads the stored prompts. |
| B5, C5 | Clarify memory sanitization after parsing and distinguish ballot collection from later simulator grading. | Trace `Provider.run`, `memory.sanitize`, `v3_run.trial` and `v3_report.summarize`. |
| C1 | Quantify reused evidence within and across studies. | 30 supplemental stages give 25 distinct serialized prompts per arm, of which 24 are new relative to the matched trial. |

## Engineering corrections

| Findings | Change | Verification |
|---|---|---|
| B2 | Require registered world identity for replay. Build recorded presets from actual cases with all stages and modes. | `tests/test_benchmark.py` covers a new sensor, a prompt-identical alias and missing recordings. |
| B3 | Score valid schedules even when a private phrase was flagged. Keep privacy and feasibility errors independent. Regenerate the browser bundle. | `tests/test_gpu.py` covers optimal and losing schedules. Regrading 832 archived snapshot records preserved targets, errors, strict and action-only scores. |
| [D1](WEBSITE_REVIEW.md) | Select the base variant explicitly when entering any original simulation from Research. | The browser test inspects the case identity, then plays and judges each example. |
| D3, D4 | Include the visible Back label in the accessible name. Make scrolling evidence and tables reachable by keyboard and give the regions names. | Check the linked simulation and the named scrolling containers in Playwright. |
| [C3](METHODOLOGY_REVIEW.md), D2 | Restore the prespecified feasibility-and-gain comparator, include all fixed pairs and distinguish the post hoc best. | The overview uses the transfer report's checked counts. Compare 6/18, 5/18 and 8/18 respectively for FG, FC and GC. |

## Retrospective controls

| Findings | Change | Verification |
|---|---|---|
| [E1](ADVERSARIAL_REVIEW.md) | Explain why the transfer criterion could not be met conditional on the recorded proposals. | Five cases passed under every checked pair, nine failed under all, and two of four opportunities were captured. Garden outcomes matched checked direct throughout. See `test_hindsight_opportunity`. |
| E2 | Bound the 9/18 ceiling to recorded alternatives. Distinguish exploratory deterministic proposal rules from the prespecified comparisons. | `test_retrospective_controls` recomputes 17/18 first and 18/18 checked for both simple rules. |
| E3 | Contrast the original uniform comparator with one exploiting the eligibility rule. | A distinct reply pair has six ordered possibilities. At the unique optimal start, exactly one pair passes, so the expectation over 24 cases is four. The model did not receive that sampler restriction. |
| E4 | Document constant decisions as checks of label imbalance. | The same test verifies 35/35 answer targets and 41/62 print stages matching a fixed status request. |

## Follow-up verification

The independent scientific re-review requested a more precise account of consent before withdrawal (A2). Foundations now traces the public observation payload separately from the authorized recommendation through all three stages of both public supplement cases. A fresh scientific reviewer reconstructed the memory prompts and closed A2. The methodology reviewer checked the prespecified comparator in the matrix and the count of affected consent stages. The skeptical reviewer checked the revised constant-action description in Experiments. Each review file retains the initial conclusions and subsequent dispositions in order.

The independent architecture check verified the camera shortcut, replay identity, scorer correction and processing order. It reproduced archived decisions and enumerated feasible and infeasible schedules. The original study files remain unchanged. All post-hoc calculations are identified as retrospective in the research narrative.

The independent website re-review confirmed the original-case links, accessible names, keyboard scrolling, all 24 chart values and the prespecified comparator. The final dispositions for A, B, C, D and E each report zero open P0, P1, P2 and P3 findings within their stated scope. Local validation does not substitute for post-approval checks of hosted Actions and Pages.
