# PRISM build log

- Shared engine and 03/04 slices. `pytest -q tests/test_slices.py` passed 3 tests in Python 3.12.14. Local llama.cpp compiled. Model, oracle integration and UI still pending.

- Scenario 02. .venv/bin/python -m pytest -q tests/test_memory.py → 13 passed, including all 14 deterministic snapshots across six cases. Only scoped source IDs may be selected. Public responses use fixed rendering, and blocked selections count as attempted disclosures. No verbatim reason was supplied in the spec.

- Scenario 05 GPU. .venv/bin/python -m pytest -q tests/test_gpu.py — 16 passed. Six cases x two stages, shared engine bid-based decisions checked against independent exhaustive assignment oracle. Private notes stay local. Leak detection is exact fixture wording only.

- Pre-extension regression passed 32 tests. Extending Case and Candidate via a registry and a visible-only Arena boundary. Targets are 5 canonical, 50 generated and 10 transfer cases. Two exploratory camera calls ran on local Qwen. No benchmark claim yet.

- 01 press tests passed 10 cases including cutoff and stale delivery. Procedural memory and GPU suites passed 25 and 26 tests.
- Arena milestone. The new registry drives five plugins, 30 named scenarios and 65 dataset episodes. Fraction-based gold caught three half-percentage rounding discrepancies. Switched the calculator to Decimal with nearest-even rounding and added regression coverage. Full pytest -q passed 71 tests, including checks for identical observations and no future stages. Live trial still running.
- Benchmark milestone. python -m prism.benchmark --out reports/reference wrote CSV, JSON and JSONL. Reference passed 174/174 stage checks across 65 episodes. No LLM was used for this result. UI pending.
- UI milestone. HTTP GET / returned 200. Gradio client exercised reset, execute, verdict, advance and a two-seed GPU reference batch (4/4). Receipt-time ablation and replay checks bring pytest -q to 77 passes.
- Inference milestone. Local Qwen2.5-0.5B-Instruct Q4_K_M ran 36 calls. All saved prompts matched current observations and all outputs rescored. Direct and prompted each passed 1/12, PRISM 8/12. The three mill stages and initial GPU allocation failed with PRISM. Press process was suspended mid-call during CPU contention, so wall times are unsuitable for performance comparisons.

## Final verification

- Python 3.12.14, editable install, pip check clean. Final pytest -q passed 78 tests including minute rollover.
- Started python -m prism.app on loopback. Once Gradio was listening, python smoke.py passed HTTP readiness, all five world selectors and 12 base replay verdicts, the Spanish exhibit reference and 4/4 GPU batch stages. Smoke uses the Gradio client and does not test visual layout.
- All 36 local calls used the same model and decoding budget. No hosted inference, deployment or real transactions. Generated and transfer cases have deterministic results only. Transfer seeds were separated but the domains were visible during adapter testing. See README for remaining limitations.

## Follow-up investigation

- Reconstructed the 36 original prompts and scores. Four PRISM answers differed from checked fields, one GPU stage and all three mill stages. The recommendation was correct at each of those stages.
- Version 2 puts the recommendation last in schema order, leaves alternatives in the evidence panel and gives all modes the same rounding and ranking conventions. Raw model decisions are still judged. Repeated the five relevant PRISM calls on the original model. It still passed 1/5 (see reports/recheck.jsonl). This intervention alone did not recover the lost stages.
- pytest -q passed 78 existing tests. Three additional audit tests passed, checking prompt alignment throughout the dataset and rejecting dropped, duplicated or modified records.
- Added field-level discrepancy reports and worked explanations from active evidence. Clock-independent arithmetic and schedule scores are displayed separately from model outputs. All 82 tests passed. The static viewer passed a Chromium walkthrough of all 12 original stages, verdict gating and mobile width on the first trial. Stronger-model trial in progress.
