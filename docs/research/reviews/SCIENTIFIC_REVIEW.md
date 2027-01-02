# Review A · Scientific research

**Initial recommendation — revise and re-review.** I found four P2 issues and one P3 issue. No P0 or P1 finding. I reviewed the local main candidate against `068c1d0`, including the pending merge of `0903746`. Locations refer to the initial draft.

## Findings

| ID | Severity | Location and evidence | Recommended correction |
|---|---|---|---|
| A1 | P2 | `PRISM_RESEARCH_REPORT.md` §§1, 3 and 5. The hypotheses section poses five questions. The broad proposal concerns reasoning from unstructured context. Even direct prompts in `prism/model.py` contain structured observations, rules and a schema. The assisted arm receives a complete decision. | State a directional retrospective hypothesis and distinguish the untested comparison with unstructured context from the actual system comparison. Keep the protocol-specific primary questions separate. |
| A2 | P2 | `docs/research/FOUNDATIONS.md` lines 35–41 and `RESEARCH_MATRIX.md` line 8. The wording suggests that public prompts expose withdrawn claim content and leaves “unsafe selections” unattributed. In `prism/memory.py`, the public fixtures withhold the protected claims. The supplemental interview retains field labels. In `reports/full.jsonl`, each baseline has 12 blocked-selection stages out of 35. The augmented condition has zero and its three errors are unsupported sources. | Distinguish retained metadata, claim filtering before prompting and sanitization after response. Identify which conditions attempted blocked selections and preserve the warning about real confidentiality. |
| A3 | P2 | `PRISM_RESEARCH_REPORT.md` §7, `docs/research/FOUNDATIONS.md` line 97 and `FINDINGS.md` line 93. The link between repeated option F and feasibility code F is underspecified. In `prism/transfer.py` the code appears in the separate router request. Proposal prompts receive spelled-out aid headings. All 54 fixed aided pairs in `reports/transfer/run.jsonl` include option F, including all 18 gain-and-cost pairs. Direct pairs include it 14/18 times. | Give these descriptive controls. Identify the 18 adaptive pairs as reused fixed responses. Separate possible effects on tool choice from possible effects on option choice. No mechanism was identified. |
| A4 | P2 | `docs/llms.txt` line 6 rules out all aggregation across families. Its final paragraph and `reports/RESULTS.md` report stage-weighted totals across five families under the same protocol. | Explain the weighting and caution against pooling different endpoints or incompatible studies. |
| A5 | P3 | `docs/research/FOUNDATIONS.md` line 77 uses “comparison … favor” and links to a report whose supplement tied 30/30. The engine advantage of 174 versus 169 belongs to the matched trial. | Correct the verb and link specifically to the matched trial or identify both comparisons. |

## Checks and limits

- Read the paper and nine chapters, the generated research page, relevant prompts, adapters, scoring code, protocols and saved traces. The contribution is defensible as a comparative engineering study. The text identifies specialized solvers, negative results, repeated measures and the limits of multimodal, privacy and generalization claims.
- Compared all 31 bibliography entries with the retrieved academic records or papers, author lists, titles, dates, venues and relevant abstracts or passages. Checked Crossref records for entries 1, 3, 11 and 13. All 31 URLs were unique, had successful retrieval records, appeared in the generated page and had citations in Foundations. The comparisons distinguish prior work from PRISM evidence. This was a targeted narrative review using saved retrievals, with abstract-level verification for some sources.
- Recounted snapshot strict and action results and the five departures on scored fields. Checked sequential paired declines at both sizes. Independently enumerated 27 policies per case from the recorded contingent and ranking prompts. The 7B direct sets contained four winners in 24 cases. The ranking sets contained five in 12. Decoding the ballots reproduced 15/36 label switches, 28/36 order switches and zero stable cases. Recomputed routing coverage and first-choice counts from the saved options.
- Ran the publication, branch artifact and transfer test modules with pytest. All 14 tests passed. The reports tree matched `0903746`. These checks did not authenticate inference, rerun models, verify deployment or test real-world effectiveness.

## Independent re-review of the corrected working tree

**Open findings at this pass — P0 0, P1 0, P2 1, P3 0.** A1, A3, A4 and A5 are resolved. The paper separates its retrospective hypothesis from the untested unstructured comparison. The saved requests distinguish tool codes from option labels. Option F appeared in 14/18 direct and 54/54 aided pairs, with 18 adaptive responses reused. The guide explains stage weighting. Engine and assisted strict passes were 174 and 169 in the matched trial and 30 each in the supplement.

**A2 follow-up · P2 · `docs/research/FOUNDATIONS.md` line 35.** The matched counts are correct. Direct and checklist each attempted blocked selections on 12 consent stages. Assisted had none and failed three for unsupported sources. The phrase “Before prompting, public fixtures withhold the protected source’s claims” still risks conflating observations with the full request. In `reports/supplement.jsonl`, stage 1 of `visitor-pdf` and `exhibit-pdf` omits A’s claim values from observations, yet the authorized `tools.recommendation.reason` renders the ribbon fact from A. Stage 2 withdraws permission and removes this attribution. Specify the observation boundary and the authorized pre-withdrawal exception. This is a documentation issue with no evidence of a post-withdrawal leak.

I matched all 31 titles, listed authors and links to saved academic records and checked citation coverage in Foundations and the generated page. Independent enumeration from recorded prompts recovered four winning direct sets in 24 contingent cases and five in 12 ranking cases. Each contingent case had 36 successes among 216 distinct-reply triples. Decoding all 108 ballot instructions reproduced 15 label switches and 28 order switches across 36 groups each. All 98 selected publication, replay, memory and scheduling tests passed. I found no other scientific regression. These checks used saved evidence without new inference.

## Final scientific verification

**Open findings — P0 0, P1 0, P2 0, P3 0. A1–A5 resolved.**

I reproduced all 138 memory prompts in `reports/live.jsonl`, `full.jsonl` and `supplement.jsonl`. Foundations now distinguishes public observations from the augmented recommendation. In both public supplement cases, the recommendation credits A while authorized, omits the ribbon claim at withdrawal and later credits C. I tested the sanitizer with prohibited selections and arbitrary prose. It blocked restricted IDs and rebuilt the explanation. Matched blocked-selection counts were 12/35 for each baseline and 0/35 assisted. All three assisted errors involved unsupported sources.

The paper, matrix and experiment guide agree on the structured comparison, stage counts and routing controls. I verified the retrospective framing, stage weighting, option F counts and reuse of fixed responses. Deterministic replay confirmed 174 engine passes against 169 assisted and a 30/30 tie in the supplement. These checks used saved responses and local code. They cannot authenticate inference or establish confidentiality.

Signed by Codex, independent scientific reviewer.
