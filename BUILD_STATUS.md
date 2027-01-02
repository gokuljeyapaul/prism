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
- Qwen2.5-1.5B-Instruct Q4_K_M matched the official SHA-256 digest. At the first three world boundaries, re-created inputs, scores and token counts were checked for 186 press, 105 memory and 99 water calls. Augmented strict scores were 62/62, 32/35 and 33/33 respectively. Blocked memory selections were rendered through the same allowlist for every mode.
- Completed and audited all 522 calls covering 65 episodes and 174 stages. Every response stopped normally. Strict stage passes were direct 1, prompted 0 and PRISM 169. PRISM completed 62 entire episodes. No output repairs. Cameras scored 20/22 and GPU 22/22. See reports/RESULTS.md for paired outcomes, action-only metrics, error categories, costs in tokens and limits.
- Five additional 1.5B calls using the original prompt passed 5/5 for the original mill and GPU cases. Across these five stages the small model passed 1/5 with either prompt and the larger one 5/5 with either prompt. The comparison provides no evidence of a prompt-only pass-count gain.
- Final pytest -q passed 85 tests. Gradio smoke covered both local trial replays, consent and generation. Headless Chromium exercised the static replay viewer over loopback for all 65 scenarios and 174 stages, including reset and verdict gating, with no off-site requests or mobile horizontal overflow. No GitHub Pages settings were changed. No external inference, paid services or deployment used.

## HackOrbit PDF alignment
- Read all ten source pages and extracted the four p.7 camera stills. The PDF-specific cases use a separate trial so previous evidence and scores remain reproducible.
- Added explicit press paraphrase, stop and renewed approval branches, a mixed A+B caption and consent transitions for visitor, staff research and exhibit translation, and GPU offer negotiation with local votes. The three adapters and Arena passed 87 tests together. A separate Qwen 1.5B local trial is running.
- Integrated a loopback visual viewer and Gradio, including independently scored engine decisions and public simulation traces. Intermediate pytest passed 105 tests. Two further checks passed for the interactive GPU and camera views against independent judges and for the field-level withdrawal comparison.
- Completed 90 local Qwen 1.5B calls and re-audited the published 522. The supplement has 3/30 direct, 3/30 prompted, 30/30 augmented and 30/30 engine passes. See reports/HACKORBIT.md for the paired analysis.
- A reproducibility test found unstable error-key ordering in summaries. Sorted errors and regenerated the supplemental summary. All 108 tests passed, including byte-for-byte static data regeneration. Gradio smoke passed. Headless Chromium exercised controls and all 76 cases / 204 stages, including mobile overflow and verdict gating, with no off-site viewer requests.
- Independent xhigh review found 0 P0, 0 P1, 2 P2 and 2 P3 issues. Protected existing trial files and delayed writes until after validation, limited authorization to complete affirmative commands, corrected staff and source-preference diagnostics and clarified late-rejection replay availability. Re-scored the same 90 responses. Eight error lists changed and all prompts, answers, gold decisions and pass counts stayed identical. All 118 tests passed.
- Independent xhigh re-review of 170088e through c5730d4 reported zero P0, P1, P2 and P3 findings. Both audits, 118 tests, Gradio smoke and Chromium (76 scenarios / 204 stages) passed again. The reviewer verified identical observations across modes on every stage. A clean archive also passed 118 tests. No deployment or paid services.

## GitHub Pages browser runtime

- Built the Pyodide bridge, swappable WebLLM providers, shared inference and research controls, export and Pages workflow. The repository owner selected GitHub Actions in Pages settings.
- 132 pytest checks passed including exact parity with 612 archived prompts. Chromium replay checks covered all 76 scenarios and 204 stages. Research smoke covered real Pyodide on 13 generated stages, including a corrected water total of +20%, JSON export and an intercepted WebLLM test double for cancellation, failure handling and comparison isolation. Cloud browser tests used a test-only certificate override for the environment proxy.
- A separate software WebGPU test downloaded SmolLM2 and entered generation. Completion is still under test. No paid inference services.
- Pyodide in Chromium independently regenerated the 612 prompts byte-for-byte and scored all 204 engine stages correctly. Gradio and viewer smoke tests passed on the integrated app. First xhigh review found 0 P0, 0 P1, 0 P2 and 2 P3 issues. Moved WebGPU help to the built-in adapters and added parameter summaries to session rows to distinguish otherwise identical experiments.
- Independent xhigh re-review through e2de1d7 reported 0 P0, 0 P1, 0 P2 and 0 P3 findings. Final pytest passed 132 tests. GitHub Actions run 53149675586 published docs at https://gokuljeyapaul.github.io/prism/. All 18 public assets matched the reviewed files byte-for-byte. Public Chromium checks passed 76 scenarios / 204 replay stages and 13 custom Pyodide stages, including the controlled adapter and fallback checks.
- Hardware limit on live verification. This host has no physical GPU. Both WebLLM models loaded and entered generation via Chromium SwiftShader. The SmolLM2 camera comparison timed out after ten minutes and Qwen cancellation was tested on the public site. A full live WebLLM verdict still needs verification on a hardware WebGPU device. Separately, local Qwen 0.5B GGUF through llama.cpp completed three new calls with the bridge prompts on the original camera stage 1. Direct, prompted and augmented decisions each failed (0/1 each), engine alone passed (1/1). This diagnostic does not change the archived benchmarks.

## First visit and release videos
- Made a ten-chapter guided decision story the default. A synthetic voice rendered locally with Kokoro reads the walkthrough. It follows the initial uncertainty, five simulations, evaluation method, strict test results and an actual model failure. The final chapter opens a custom water experiment.
- Recorded a local narrated 1280×720 Playwright tour with AAC audio and English captions. Verified frame samples, chapter transitions and duration (180 seconds). Also captured 76 cases / 204 stages with their measured decisions, indexed into 76 MP4 chapters over 17 minutes. The captured pass totals across the two separate datasets matched the replay data.
- Browser checks covered both initial choices, synchronized narration and seeking, 320 / 375 / 1280 pixel widths, the generated failure link and custom experiment. All 76 scenarios passed the existing Chromium smoke test.
- First xhigh review reported 0 P0, 0 P1, 0 P2 and 2 P3 findings. Corrected the public caption graph and brought chapter text back into view during mobile narration. The expanded mobile test passed including seeks to 20, 90 and 135 seconds, plus the matching visitor replay link. Research checks passed across 13 generated stages with real Pyodide and a WebLLM double.
- Independent xhigh re-review through 0b30cf3 found 0 P0, 0 P1, 0 P2 and 0 P3 issues. Final pytest passed 133 tests. Actionlint passed on the release workflow.
- GitHub Pages published the guide. The public story test passed with narration and all 22 served assets matched the repository. The first release run stopped before publishing because Playwright 1.56 could not install dependencies on Ubuntu 26.04. Pinned the recording job to Ubuntu 24.04 and kept the reviewed tag immutable.

## Guided controls and accessibility

- Reproduced the disabled replay action. Added a verdict action, continuation, final restart, visible fallback source, four tab guides, persistent Light/Dark/High contrast choices and a linked llms.txt.
- Local pytest passed 133 tests. Playwright checked all 76 cases and 204 stages, release frame layout across 204 stages, story audio and interactions, and keyboard replay and preference persistence at 320, 820 and 1280 pixels. Sampled axe checks for contrast, labels, select and button names across three themes returned no violations after correcting the world numbers. This is a partial accessibility check.
- Research smoke passed 13 generated stages, export, simulated WebLLM, cancellation and fallback. Chromium rejected the CDN certificate here. Playwright intercepted only pinned Pyodide CDN requests and fulfilled them with the actual files fetched using curl with system trust. No production network behavior changed.
- Independent xhigh review caught Next evidence contrast and fallback visibility after scrolling. Both fixed. Re-review returned zero P0, P1, P2 and P3 findings.

## PRISM Challenges v1

- Frozen protocol, prompts, simulator, oracle and model hashes in 4d95f83 before drawing the 24 transfer episodes. PRISM aids include the current balances only. Agents see no future shock, full strategy or passed/failed fields.
- 52 deterministic checks passed, including all legal branches under both shocks. The symbolic one-step policy solved 19/24, and the lookahead policy solved 24/24. The 1.5B run finished all 96 calls. Reconstructed all of its prompts and scores. Direct passed 4/24, partial aid 2/24. Verified both 7B shard hashes and started local inference.
- Completed all 96 calls with Qwen2.5 7B Q4_K_M. Direct solved 7/24 and partial PRISM 4/24. The audit replayed all 192 calls across both models against the frozen prompts, menus, transitions and verdicts. Report regeneration matched byte for byte. See reports/branch/README.md for outcomes, limitations and pair counts.
- Local pytest passed 187 tests. Playwright exercised all 180 possible two-action choices under the sampled shocks in three themes, plus the original 204 stages, mobile story, narration, guide, theme switching and keyboard replay. The human challenge serves precomputed branches. Fresh model inference runs locally through the Python command only.
- PRISM Challenges v1 review fixes passed 188 tests and the three-theme browser smoke test. At 375×670, choosing C in episode 16 and restarting after the verdict both return focus to the visible task above the evidence. The final move focuses the result heading.
- Added registration for compatible two-turn worlds, generators and judges outside the staged benchmark. The independent second and third reviews identified missing registration and hardcoded v1 UI labels. The medium-effort fixes include a second registration test and single-episode browser test. All 189 pytest tests passed. The frozen score report and recorded outputs were unchanged by these fixes.
- Fourth independent xhigh review returned zero P0, P1, P2 or P3 findings. Final local run passed 189 tests and the browser challenge checks.

## PRISM Challenges v2

- Froze the trial design and inference code before sampling in c7fe762. Two independently assigned domain authors produced ferry and festival generators with separate payoff implementations. Both mechanics agreed with the alternative judges across 36,000 development outcomes.
- 59 deterministic v2 checks passed on development and new transfer inputs. The suite checks disjoint optimal moves, strict fixed-response loss, evidence isolation, all four selector choices and bounded verification. Started the matched local runs using pinned 1.5B and 7B GGUF checkpoints.
- Both runs completed without retries. Replayed 179 small-model and 187 large-model calls. Verified prompt counts and digests with both pinned checkpoint vocabularies. The 7B primary comparison tied at 2/24. Checking direct 7B proposals scored 4/24. Full symbolic search scored 24/24.
- All 250 pytest checks passed. The v2 Playwright test verified 648 policies and 192 model/aid views in each of three viewport/theme combinations.
- First independent xhigh review reported one P3 methods wording issue. A medium-effort agent corrected the distinction between verifier scores and independent optimality flags, and documented the constant-A diagnostic. A separate second xhigh review returned zero P0–P3 findings. Final pytest passed 250 tests. V1, original replay, story, mobile guides and accessibility theme smoke checks remained green.

## PRISM Challenges v3

- Opened feature PR #1. GitHub Actions passed the initial checks and the protocol commit f9dff49 before the final site and recordings were added. Renamed the evaluation series while preserving existing Python imports, URLs, frozen protocols and recorded evidence.
- Fourteen initial checks passed for disjoint seeds, counterbalancing, hidden-shock isolation and synthetic selectors. The pinned local 7B run uses six new cases in each v2 domain.
- Completed 12 generations and 108 rankings. Verified token counts and digests using both pinned 7B shards. No case kept a single plan throughout. Changes occurred in 15/36 fixed-order groups and 28/36 fixed-label groups. Generation and plurality each passed 3/12, checking passed 5/12 and full search passed 12/12.
- Local pytest passed 266 tests. Chromium verified all 108 saved choices at widths 1280, 375 and 320, plus the episode 2 walkthrough. The static Python bundle was unchanged and all site scripts passed Node syntax checks.
- Fixed the offscreen episode 2 verdict. Episode changes, letter and row changes, and reset now scroll only when needed. Chromium passed tests/v3_smoke.py at 320×680, 375×750 and 1280×750, including the initial linked heading, full visibility of controls and feedback, retained button focus and all 108 saved layouts. Node syntax validation passed for docs/challenges.js.
- After CI reported a clipped verdict, tightened spacing at widths up to 400px and shortened the plan key. Local Chromium passed all 108 layouts and full-visibility assertions at 1280×750, 375×750, 320×680 and 320×568. At 320×568 the episode 2 verdict ended at or above 528px across five local font settings. CI rerun pending.

## HackOrbit video and adaptive transfer

- Published the captioned three-minute submission at v0.3.0 from main 068c1d0. Downloaded both new assets and compared them byte for byte. The MP4 has 4,500 frames and 180 seconds of video and audio. It reuses the earlier Playwright capture for the five simulations and adds new v3 footage and local Kokoro narration.
- Frozen routing design ead17d3. Three separately authored domain modules matched independent scoring implementations on all 18,000 development options. Four development checks passed. The final pre-sampling implementation spells out the tool labels and counts malformed answers as failures.
- All three release jobs completed successfully. The public release includes both submission assets and four supplementary assets. The held-out freeze is 02eff9c. Verified all three Qwen2.5 14B Q4_K_M shard digests before sampling. The first 25 prompts and choices replayed against the frozen runner.
- The 14B pilot completed 90 local calls. Token verification reproduced the saved report byte for byte. Direct 2/18, checked direct 6/18, adaptive first choice 1/18, adaptive checked 7/18, fixed gain and cost checked 8/18, exhaustive search 18/18. The declared transfer criterion failed. All 273 pytest tests passed. Playwright verified the separate offline results viewer for every case and domain filter at 320, 375 and 1280 pixels through a loopback server.
