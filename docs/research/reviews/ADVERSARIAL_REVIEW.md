# Review E · Skeptical academic review

Independent review of the publication candidate against `068c1d0`, including the pending transfer study. **Revise the interpretation.** I found four P2 issues and no P0 or P1 issue. These are retrospective diagnostics. Preserve the frozen protocols, original denominators and reported comparisons.

The strongest evidence concerns the source of the decisions. The specialized engine already passed 174/174 stages before a model saw its recommendation. Later exact checkers evaluate small, fully specified objectives. Their gains on fixed proposals demonstrate recoverable selection errors. The evidence supports an auditable engineering comparison. It leaves the value of the shared representation, independent model reasoning and transfer to unfamiliar interfaces unresolved.

## E1 · P2 · The routing criterion became unreachable on the recorded proposals

`PRISM_RESEARCH_REPORT.md` §§6–7 and `docs/research/FINDINGS.md`, routing pilot. Comparing the three fixed checked verdicts in `reports/transfer/run.jsonl`, all fail on nine cases and all pass on five. Only four cases allow the route to change correctness. The adaptive selector succeeds on two of those four. Every route gets exactly the same three garden cases right as checked direct. Even perfect hindsight cannot beat that comparator in every domain. Against checked direct and checked feasibility plus gain separately, hindsight adds at most three wins with zero losses, giving a minimum two-sided paired p-value of 0.25.

Report this conditional bound. Separate the lack of opportunity to improve from the router's performance where its choice mattered. A future study should estimate how often fixed tools differ on a separate development draw before setting sample size.

## E2 · P2 · A simple proposal rule reaches the ceiling

`docs/research/FINDINGS.md` and `LIMITATIONS.md`, transfer. Using only the displayed feasibility and gain columns, sort feasible rows by descending gain, preserving A–F order on ties. The first option passes 17/18 and the top two with `prism/transfer.py`'s checker pass 18/18. Sorting instead by gain minus cost without filtering feasibility gives the same totals. The first rule misses rune index 2 on a gain tie, the second misses rune index 0 on feasibility. Neither uses the key to generate proposals.

Scope the 9/18 hindsight ceiling to the three recorded model responses. Add the simple rules as exploratory checks of simulation difficulty. Test them prospectively on draws where high gains can conceal large costs or infeasibility.

## E3 · P2 · Eligibility changes the interpretation of the uniform control

`docs/research/FINDINGS.md`, contingent study. The published 24/9 expected checked passes correctly use all nine reply pairs per start. But `prism/v2_judge.py`'s qualification rule guarantees that a winning policy uses different replies. Drawing uniformly from six ordered distinct pairs per start and using the same checker succeeds on 36 of 216 proposal triples in each of the 24 cases. That gives four expected passes, numerically matching the checked 7B direct score.

Disclose this sensitivity alongside the original control. This comparator exploits knowledge of the sampling filter absent from the prompt. The numerical match cannot establish equivalence or identify how the model chose its replies.

## E4 · P2 · Action labels can reward constant decisions

`docs/research/EXPERIMENTS.md` and `FINDINGS.md`, matched trial. In `reports/full.jsonl`, counting each stage once, all 35 consent targets require `answer`. The action score cannot test withholding a whole answer in this cohort. Always choosing `seek_status` matches 41/62 print actions versus 42/62 direct. Adding uncertainty true and tradeoff false also satisfies the print judge on those 41 stages.

Report the target imbalance near the action results. Keep field authorization separate from whole-answer abstention. Include both decision types in a future consent cohort.

## Verification and scope

I inspected study code, protocols, publication copy, the discussions of verification and generalization in Foundations and references [17], [18] and [28]. I regenerated the contingent and transfer reports in memory and matched the saved JSON. I enumerated the distinct-reply triples, recomputed proposal rankings from the transfer rows and tallied matched targets. No new inference or deployment was performed. Replay cannot authenticate model execution, historical blinding or external validity.

## Independent re-review of the corrected candidate

**Open findings — P0 0 · P1 0 · P2 0 · P3 0.** E1–E4 are resolved. I checked the working tree against main at `068c1d0`. The original records are unchanged and the transfer files match `0903746`. Both saved result sets for contingent planning and transfer matched a fresh replay in memory.

- **E1.** Only four cases permitted a change in correctness. The router succeeded on two. Enumerating all 16 possible patterns of success on those four cases confirmed the smallest attainable two-sided p-value for improvement was 0.25 against each checked comparator. Every garden result matched checked direct.
- **E2.** I parsed the displayed columns from the recorded feasibility–gain and gain–cost prompts. Both simple rankings achieved 17/18 first and 18/18 after checking. Rune 0 exposed an infeasible choice and rune 2 a gain tie. The corrected report confines 9/18 to the recorded aided responses.
- **E3.** In each of 24 cases the verifier selected a passing policy in 81 of 729 unrestricted triples and 36 of 216 distinct-reply triples. The latter control uses a sampling restriction absent from the prompts. The report and findings distinguish this sensitivity analysis from the original comparison.
- **E4.** I counted 35 answer targets and replayed the constant status request through the print judge on all 62 direct histories. It passed 41 strictly. Direct matched 42 actions. During re-review the consent row in `EXPERIMENTS.md` still suggested abstention was tested. I verified the correction to describe source selection and the constant answer target.

I compared the paper, study index, findings, limitations and static research page with these checks. The site summarizes selected comparisons and links to the detailed controls. All 14 tests in `tests/test_publication.py` and `tests/test_transfer.py` passed. This was a local audit of archived responses and scoring, without fresh model inference or live deployment checks.
