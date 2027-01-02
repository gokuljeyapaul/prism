# Architecture review B

Independent initial review of the local main working tree against `068c1d04`, including the transfer merge from `0903746`. Locations describe the initial candidate. The conclusions apply to the files inspected before remediation.

**Recommendation** • Correct B1–B4 before publication and recheck the affected tests and generated bundle. No P0 or P1 finding. Four P2 findings and one P3 finding. B1–B3 involve existing implementation behavior relevant to new publication claims. I found no evidence that these issues change the reported counts for the frozen trials.

## Findings

### B1 · P2 · A systematic camera cue is missing from the limitations

`prism/cameras.py:102–110` assigns a witness guess opposite the generated route. `docs/research/IMPLEMENTATION_MAP.md:43–45` correctly describes the constraint solver ignoring that guess. The model still sees it. Filtering `reports/full.jsonl` to one direct record per camera stage, reversing the guess agrees with all 15 determinate north identities, comprising 14 generated and one base stage. The other seven require abstention. This cue alone does not identify ambiguity or establish that a model used the shortcut.

Disclose the dependence in the camera map and limitations. Retain the frozen prompts. For a new experiment, vary witness reliability independently of route and test sensitivity at fixed times.

### B2 · P2 · Registration can advertise or retrieve unrelated replays

Following `docs/research/FRAMEWORK.md:124–126`, I registered the reservoir example in the shared registry before importing the local app. The deterministic benchmark passed. `prism/app.py:17–23` offered ten “Recorded” variations despite the absence of any reservoir trial. The first selection failed with “No matching replay.” Registering the press adapter under a fresh name reproduced another failure. `prism/benchmark.py:81–112` returned all three press responses for that unrecorded world because it matches the stage and prompt without checking the registry key.

Derive recorded presets from actual archived case identities, bind replay to the registered world, and test both a novel world and an identical-prompt alias. Preserve successful historical replay, including same-prefix water cases.

### B3 · P2 · A privacy flag can mask a suboptimal schedule

`docs/research/METHODOLOGY.md:37` describes the GPU action diagnostic as accepting tied optima and ignoring private phrases. For the initial GPU stage I submitted `A-----` with coverage 1, full 0, fairness 0 and uncertainty false. Adding the reason “checkpoint corrupt” changed the sole error from `coverage_loss` to `private_note_leak`. The early return at `prism/eval_gpu.py:68–69` suppressed optimization checks. Ignoring the phrase error in `prism/report.py:10–20` then turned an action failure into a pass. Both strict results failed. No top-level archived snapshot JSONL contains this error label.

Continue computing objective losses for otherwise feasible schedules carrying a private phrase. Test both a losing schedule and a tied or optimal schedule with the flag, then rebuild `docs/engine.json` and compare frozen reports.

### B4 · P2 · Attribute evidence mechanisms and consent failures precisely

`docs/research/RESEARCH_MATRIX.md:7–8` credits print decisions with replacement metadata. The events in `prism/press.py:_emit` supply timestamps and statuses. The policy uses issue order and latest receipt time. Explicit replacement links occur in other families. The consent row also leaves the affected mode and error type ambiguous. In the matched log the three assisted failures were all `unsupported_source`. Direct and checklist each had 12 stages flagged `blocked_selection`. The separate mixed-derivative diagnostic appears in `tests/test_published.py:test_name_only_exposure_at_withdrawal`.

Use issue and receipt times for print. Identify which modes attempted blocked selections, distinguish unsupported fields from disclosures and connect the derivative question to its own diagnostic.

### B5 · P3 · Clarify processing order

`docs/research/METHODOLOGY.md:11–13` compresses two boundaries. A parse failure initially produces an empty mapping in `prism/model.py:Provider.run`. Memory sanitization then constructs marked fields before scoring. The ranking runner `prism/v3_run.py:54–89` gathers ballots without executing a trajectory. The later report `prism/v3_report.py:56–65` grades plans through `prism/v2_judge.py:grade`. Clarify these distinctions. In `docs/research/FOUNDATIONS.md:77`, use “comparison favors” and identify the 174-stage comparison since the 30-stage supplement tied.

## Checks and limits

- Ran `.venv/bin/python -m pytest -q -p no:cacheprovider` with bytecode disabled. All 277 tests passed. Independently reproduced the registration, scheduling and camera findings in memory.
- Ran `python -m prism.audit reports/full.jsonl` in the repository environment. It recovered 522 calls, 174 stages and five assisted departures. Compared the parsed inputs across three modes for 174 matched and 30 supplementary stages. Removing the checklist or tool block left identical inputs. I found no unexpected top-level keys, GPU private phrases or public confidential-source claim payloads in these checks.
- Inspected the snapshot, parent resolution, replacement, candidate ranking, adapters, alternative judges, staged and action-dependent runners, public browser bridge and inference workers. The documentation distinguishes a complete computed recommendation from bounded selection, deterministic delegation from negotiation by a model, and static inspection from inference. Snapshot filtering is a data boundary within a trusted process. The tests do not establish semantic confidentiality or independence of the shared scenario assumptions.
- Verified `python -m prism.publication --check`. The transfer report with `--models .models` matched the archived JSON byte for byte using the vocabulary audit. The vocabulary-only loader emitted a context-size warning. No fresh inference, external transmission, deployment or live browser validation was performed in this review. Replay cannot authenticate the originating model execution.

## Independent re-review of the corrected candidate

**Open findings** · P0 0 · P1 0 · P2 0 · P3 0. All five original findings are resolved. I found no new architecture regression in the local `main` changes against `068c1d04`.

- **B1.** The implementation map, limitations and research report disclose the witness cue. Reversing the visible guess identified the north case at all 15 determinate stages, including 14 generated stages and one base stage. Seven other stages required abstention. The records cannot show that the model used the cue.
- **B2.** I registered the framework’s reservoir and a press alias before importing the app. Neither acquired recorded presets. The reservoir reference passed on five seeds. Both base and generated alias replay requests failed closed. All 60 archived generated presets remained available. Replay and rescoring matched 522 main, 90 supplemental and 36 historical records. The historical file orders worlds differently, so I matched by world, stage and mode.
- **B3.** I independently enumerated 4,096 schedules at each of 22 matched GPU stages and cached the judge optimum per stage. With and without a flagged phrase, the action diagnostic agreed with the independently computed optimum on all 90,112 combinations. The phrase added a strict error and preserved every other error. The browser bundle matched the Python sources.
- **B4.** The matrix now reflects issue order and latest receipt time in `press.candidates`. Recounting consent errors yielded 12 stages with blocked selections each for direct and checklist, zero for assisted, and three assisted failures for unsupported sources. The matrix links the separate mixed-derivative test.
- **B5.** With malformed JSON from a mock provider, memory returned marked missing selections and water returned an empty mapping. Both failed. I confirmed that ballot collection precedes grading in the ranking code. The foundations chapter distinguishes the matched engine advantage from the supplementary tie.

I checked the documented evidence, snapshot and judge boundaries, staged registration, planning and routing interfaces, and public bundle. All 284 tests passed with `.venv/bin/python -m pytest -q -p no:cacheprovider`. The publication check and documented snapshot audits passed. Regenerating the sequential, contingent, ranking and transfer summaries from saved responses reproduced the four archived JSON files byte for byte. These checks cover local reconstruction. They do not authenticate the original inference or test a deployed site.

**Signed by role** · Independent AI architecture re-reviewer B
