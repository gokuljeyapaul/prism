# Review D · Website and publication

**Initial recommendation — revise and recheck.** Independent inspection of the local main candidate against `068c1d0`, including the pending merge of `0903746`. Locations refer to the initial candidate. No P0 or P1 issue observed.

## Findings

| ID | Severity | Location and evidence | Recommended correction |
|---|---|---|---|
| D1 | P2 | `tools/research.html:45–48`, `docs/routes.js:6–10`, `docs/viewer.js:196–215`. The foundations section promises original cases. Following Museum with Enter opened the supplementary public visitor case, split `supplement`, variant `visitor-pdf`. The other four links opened their original cases. The smoke test checks the world and provider only. | Select the base variant on research routes while preserving the ordinary simulation defaults. Check the loaded split and variant in `tests/publication_smoke.py`. |
| D2 | P2 | `prism/publication.py:123–139`. The only fixed comparator in the routing chart was gain plus cost at 8/18. That was the best pair identified after comparison. The primary fixed comparator in `reports/transfer/PROTOCOL.md` was feasibility plus gain at 6/18, below adaptive checking at 7/18. The chart omits this distinction even though the archive documents it. | Show the primary fixed condition from `FG_checked` and identify the displayed best pair as selected after comparison. Retain the failed cross-domain criterion. |
| D3 | P2 | `docs/index.html:173`. On the linked simulation, the previous-stage button visibly reads “Back” and its accessible name is “Previous evidence”. Axe flagged a label mismatch in each theme. It persists when enabled at stage two. This predates the new links and affects speech access. | Include the visible label in the accessible name, for example “Back to previous evidence”. Check the enabled control after moving forward. |
| D4 | P3 | `docs/index.html:191,325,383,433`. Axe flagged scrollable regions without explicit keyboard focus. At 320 px the stage table required 487 px inside 262 px. Native Chromium Tab and arrow scrolling worked in my manual test, so this is a portability risk. | Give overflowing evidence and table wrappers explicit keyboard focus and descriptive accessible names. Verify arrow scrolling on narrow screens. |

## Evidence and limits

- Tested the locally served publication and Arena in Playwright with system Chromium. Checked 15 research widths from 320 to 1920 px in light, dark and high contrast with all disclosures expanded. No document overflow. Inspected desktop, tablet and phone captures. Ran axe on the research page, Story, Museum, Lab, Benchmarks and the three planning explorers. The expanded research page had no reported violations in those runs.
- Tested the skip link, keyboard navigation, citation expansion, all five recorded simulations through verdict, Story launch, Lab entry, dataset switching, both sequential choices, policy edits and label and row changes. Episode two switched from failure to pass after changing letters. No page exceptions or failed asset responses in these runs.
- Checked all 22 chart values and denominators against the stage logs and four study result files. Arena totals matched the 174-stage and separate 30-stage records. All 31 academic links matched the bibliography. The five concept links connect to relevant sources. Local HTML references and repository file destinations resolved against the candidate.
- JavaScript syntax, `python -m prism.publication --check`, browser bundle parity and actionlint on CI and Pages passed. Pages requires verification and uploads the docs directory from main. A targeted scan of site text and transfer artifacts found no obvious credentials or private local paths. Review records under docs will also be public.
- This review covered local rendering and static deployment configuration. Live model inference, external citation availability, remote Actions execution and production deployment were outside this check. No publication was performed.

## Independent re-review of the corrected candidate

**Open findings** · P0 0 · P1 0 · P2 0 · P3 0. I found no remaining website blocker in the local main changes against `068c1d0`. I reviewed the generated site served from `docs/` and its source.

- **D1 resolved.** I followed the five concept links in Chromium using Playwright. Each opened the requested world in replay mode with split `original` and variant `base`. Each produced a verdict. Museum opened the original consent case.
- **D2 and C3 resolved.** The adaptive chart shows checked feasibility and gain as prespecified at 6/18, feasibility and cost at 5/18, and gain and cost as the post hoc best at 8/18. Adaptive checking scored 7/18. The page retains the failed across-domain criterion, bounds the hindsight result to recorded proposals and identifies the exploratory proposal rule. I compared all 24 chart values, denominators and labels with the stage logs and four study reports. The overview distinguishes complete recommendations, partial assistance and checking submitted proposals.
- **D3 resolved.** The enabled Back control at stage two has the accessible name “Back to previous evidence”. Enter in Print and Space in Museum returned to stage one and disabled Back.
- **D4 resolved.** I verified focus and accessible names for the evidence history and five table regions at 320 px. Arrow keys scrolled every overflowing region. The proposed plans fit without scrolling. The stage table needed 487 px inside 262 px in light and dark themes and 564 px in high contrast.

I checked the expanded research overview at 19 widths from 320 to 1920 px and the Arena views at 11 widths from 320 to 1440 px in all three themes. I observed no page overflow. Axe reported no violations in 15 checks covering Research, Museum after judgment, Research Lab, Benchmarks and Story in those themes. I exercised the skip link, citation focus, Story launch, dataset switch, sequential moves and policy editing. The published and supplementary selectors showed 65 scenarios with 174 stages and 11 with 30 respectively. All 31 citation URLs matched the bibliography and returned HTTP 200. Local asset links and repository file destinations resolved against the candidate.

All 284 Python tests passed. The publication, ranking and Research Lab smoke tests passed, including 108 ballot layouts at four sizes and 13 generated stages using Pyodide. The adapter test used a model double. JavaScript syntax, publication regeneration parity, Python bundle parity and actionlint passed. Pages requires verification before uploading `docs/` from main. I found no untracked site files or obvious credentials or private filesystem paths in a targeted scan of site text.

These checks cover local Chromium and static workflow configuration. Automated accessibility testing has limited coverage. I ran no live inference, remote Actions or deployment.

**Signed by role** · Independent AI website and publication re-reviewer D
