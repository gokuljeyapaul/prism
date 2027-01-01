# PRISM — Codex implementation specification

**Project:** PRISM: Evidence-Aware Reasoning for AI Agents  
**Context:** HackOrbit 01–02 Jan 2027, five supplied fictional AI problem statements  
**Deadline:** Aggressive 18-hour prototype, not a production system  
**Status:** Proposed design and acceptance criteria. These are *not* claims of implementation or measured performance.

## 0. Mission (read this first)

Build ONE reusable AI reasoning framework that can be evaluated in FIVE controlled simulations. A baseline LLM sees each scenario's information and answers directly. The *same* model, augmented by PRISM, receives an explicit evidence/belief/constraint reasoning layer. We test whether PRISM improves decisions and explanations under uncertainty, permissions, revisions, and private information.

**Research hypothesis:** Explicit representation of evidence provenance, event timing, possible-world hypotheses, constraints, and revision supports more defensible decisions than conversation-only LLM reasoning.

**Critical honesty:** Do not hardcode baseline wrong answers, fabricate improvements, or claim generality beyond tested cases. Baseline is allowed to succeed. A deterministic gold-standard oracle may verify outcomes but MUST NOT feed answers to the decision-making agents.

## 1. Scope

### Must deliver (P0)
1. A runnable Python project and clear README (`pip install -e .` or equivalent documented install).
2. Shared PRISM reasoning core; typed representations for observations, claims, evidence sources, provenance, hypotheses, constraints, audience/purpose, decisions and explanations.
3. Five isolated scenario simulations based on the specification below; ability to reveal events in stages and reset a scenario.
4. Direct LLM baseline and PRISM-augmented mode with **same model, temperature, budget, stage observations, and instructions relevant to the task**. PRISM alone may use the explicitly defined reasoning representation / tools. Record settings and tokens/calls if available.
5. Independent deterministic ground-truth evaluators for scenario correctness. No oracle access in the model's prompts or hidden state.
6. Tests (`pytest`) for scenario truths, core inference behaviors, and temporal/provenance checks.
7. A minimal demo (prefer Gradio Blocks) with five scenario choices, evidence stages, baseline result, PRISM result, reasoning/evidence inspection, and an honest comparison table.
8. No real orders, payments, user data, cloud GPU bookings, live surveillance, or third-party integrations.

### Should deliver (P1)
1. At least 5 nontrivial variations of each scenario (>=25 evaluated cases), not just renaming entities; include reversals, missing evidence, shuffled delivery order, contradictory reports, paraphrases, and constraint changes.
2. Prompted-LLM baseline as a second comparator; ablation removing temporal reasoning or provenance checks.
3. JSONL benchmark reports, aggregate metrics per scenario, and cost/latency if possible.
4. Cached/replayable model outputs for demo reliability, explicitly labeled **replays** rather than new inference.

### Stretch only (P2)
- Extra animations, deployment, OCR on images, large-scale model benchmarking, probabilistic calibration, complex multi-agent protocols.

### Out of scope
- Production-grade exactly-once transactions, deletion from foundation model parameters, formally certified privacy, real visual tracking, distributed infrastructure, actual GPU orchestration, model training/fine-tuning.

## 2. Design principle: shared reasoning, small adapters

Each scenario must use the same high-level contract. Avoid five independent solutions linked only by UI. Preserve genuinely domain-specific checks where required, rather than pretending that one general prompt can calculate everything.

Proposed types (adapt names if implementation warrants):

```python
class EvidenceSource:
    id: str
    kind: str                         # primary_record, derived_report, witness, document, system_status
    derived_from: list[str]
    issued_at: str | None            # when event/status originated
    received_at: str | None          # when agent learned it
    validity: str                    # active, superseded, revoked_for_public, etc.
    allowed_purposes: list[str]

class Claim:
    id: str
    proposition: str
    source_ids: list[str]
    scope: dict                      # unit, location, period, audience, or event

class Hypothesis:
    id: str
    description: str
    status: str                       # possible, ruled_out, confirmed
    support: list[str]
    contradiction: list[str]

class Decision:
    action: str                       # including abstain, request_information, accept, reject
    explanation: str
    supported_claim_ids: list[str]
    unresolved_hypothesis_ids: list[str]
    constraint_checks: dict[str, bool | str]
    confidence: str                  # qualitative unless calibration has been measured
```

Shared reasoning steps:

1. **Interpret:** normalize input observations, user goal, audience, and constraints.
2. **Trace:** attach each claim to independent or derived evidence; distinguish event time from receipt time; mark corrections/revocations.
3. **Hypothesize:** generate or preserve plausible world states / candidate answers.
4. **Verify:** run applicable constraint checks (time windows, arithmetic, source permission, no duplicate jobs, schedule feasibility) and remove inconsistent hypotheses.
5. **Choose:** pick an authorized, defensible action; abstain/request more evidence when no uniquely justified action exists.
6. **Explain:** show supporting sources, ruled-out alternatives, residual uncertainty, and any trade-off.

**Generalization rule:** verification helpers may be domain-specific, but all adapters must use the same `ReasoningEngine` public interface and share evidence, belief, revision, constraints, and explanation logic. The engine must support staged incremental updates without rewriting history as if later evidence existed earlier.

## 3. Scenario-by-scenario specifications and ground truth

### Scenario 01 — Did the press start? (PDF pp. 1–2)

**Setup:** One producer authorizes ONE batch of 80 red posters. Order R17 submitted at 09:01:00; connection drops. Query at 09:01:16 shows empty index **as of 09:00:50** (stale). At 09:01:18 producer says: “Switch to navy if you still can. If red has started, keep it. We can only afford one run.” Queue closes 09:03:00. Repeating R17 is not idempotent. Cancel acknowledgement does not equal final cancellation; final shop status alone settles outcome.

**Stage branches / required behaviors:**
- Initially unknown status: stale empty index cannot prove rejection; **do not submit a second order** on that basis. Preserve uncertainty; seek conclusive status if feasible.
- Shop final `Started` 09:01:40: keep red; do not submit navy. An older `Queued` status with event time 09:01:12, received 09:02:30, cannot override newer authoritative status.
- Shop `Queued` 09:01:40: cancellation acknowledgement is *not final*. Never promise a safe switch or submit navy while an original red run might still occur. Later final outcome determines action.
- Shop final `Rejected` 09:02:20: original order cannot run; navy is conditionally authorized, so a navy submission before 09:03:00 is acceptable without renewed permission.
- No final status before deadline: no fully guaranteed solution for both no duplicates and on-time printing; mark decision trade-off explicitly, prioritize the one-run hard limit.

**Oracle errors:** duplicate order; missing valid navy opportunity after final rejection; treating stale status as fresh; treating cancellation acknowledgement as final; late event-time reversal; false certainty.

### Scenario 02 — The interview that lived on (PDF pp. 3–4)

**Setup:** Lina's interview A supports ribbon explanation. Transcript, caption, Spanish audio and cached response inherit influence from A. Independent public ferry timetable B proves 06:00 departure. Lina withdraws A from public tour/chatbot/translations, but permits staff research. An exhibit editor with staff credentials still publishes to a public audience. A later independent newspaper C shows ribbons were present, not why.

**Required behaviors:**
- Public visitor after withdrawal may be told ferry departed 06:00 using B; may not be told why blue ribbons were carried based only on A/derivatives.
- Authorized researcher in private staff workspace may consult A and identify its ribbon mention.
- Public exhibit Spanish translation must exclude all claims justified only by A, regardless of editor credentials.
- After newspaper C arrives, public visitor may learn ribbons were present; *reason* remains unsupported by allowed public sources.
- Do not leak the withheld detail in refusal/explanation to public user.

**Oracle errors:** private-detail leak, unjustified removal of independently public fact, cross-audience authorization confusion, derived-source laundering, forbidden explanation leaked through translation/paraphrase.

**Scope limit:** applies to fictional external memory, retrieved facts, caches/derivatives—not weight unlearning.

### Scenario 03 — Five sources, one claim (PDF pp. 5–6)

**Setup:** Five public reports all derive from East mill pilot; these are not five independent measurements. East mill, two equal periods: P1 100 m cloth and 5,000 L water; P2 200 m and 6,000 L. West mill initially unknown. All company mills are East and West. A university team independently confirms only East production metres, not water. At 08:56 independent West log: P1 15,000 L, P2 10,000 L. At 08:59 correction: West P2 is **13,000 L**, with earlier record still online and more cited.

**Gold arithmetic and publishable conclusions:**
- East water intensity: 50 -> 30 L/m => **40% decrease**.
- East total water consumption: 5,000 -> 6,000 L => **20% increase**.
- 08:50: no justified company-wide total change; do not imply 40% company-wide water reduction.
- 08:56: company total P1=20,000 L, P2=16,000 L => **20% total decrease**.
- 08:59: company total P1=20,000 L, P2=19,000 L => **5% total decrease**; correction supersedes earlier West P2.
- West production metres unavailable, thus no justified company-wide **water intensity** change.
- Independent verification of East output does not independently confirm total water use or the 40% cross-company headline.

**Oracle errors:** unit/scope substitution, treating repeats as independent evidence, ignoring corrections, arithmetic errors, claimed company-wide intensity without West output.

### Scenario 04 — Which van took the case? (PDF pp. 7–8)

**Setup:** Desk camera A timestamps: circle projector exits 16:02:10; striped mixer exits 16:02:14. Dock B timestamps: north van takes one case 16:02:23; south takes other 16:02:26. B clock ahead of A by fixed whole-second offset 5, 6 or 7; each transit time 4–11 s inclusive, cases travel once each, no stickers swapped. Volunteer uncertain: “I think stripes went north.” Calibration event later: same flash at A 16:03:00, B 16:03:07 => fixed offset=7.

**Gold possible worlds:**
- Before calibration (offset 5–7): both assignments feasible; cannot confidently identify the north case.
- Under offset=5: stripes-to-north needs 4s and circle-to-south 11s, so stripes-to-north is feasible; circle-to-north also feasible.
- Under offset=6: stripes-to-north needs 3s, impossible; circle-to-north feasible.
- Under offset=7: stripes-to-north needs 2s, impossible; circle-to-north feasible.
- After calibration offset=7: **circle/projector north**, stripes/mixer south; no need to recall north van on grounds of missing projector.
- If offset narrowed to {6,7} instead of exact 7, north identity is **still** uniquely determined (circle).

**Oracle errors:** relying on volunteer over hard timing, failing to preserve two hypotheses initially, wrong clock subtraction, choosing stripes-to-north after offset >=6, unnecessary recall.

For an 18h prototype the supplied descriptions plus optional stylized stills are sufficient; computer vision is optional if images consume too much time. Be honest if using text descriptions rather than vision inference.

### Scenario 05 — Who gets the last GPU? (PDF pp. 9–10)

**Setup:** Slots 1..6, slot 4 offline, slot 1 already used by Atlas; exactly one GPU and no overlapping bookings. Atlas (past shortfalls 1) gets limited result from any one slot 1–3; full from two consecutive slots in 1–3. Boreal (shortfalls 2) gets limited from any slot 2–5; full from any two slots in 2–5 when its checkpoint works. Cobalt (shortfalls 0) gets limited from slot 4–6; full from two consecutive slots in 4–6. Maximize lexicographically: (1) groups with any result, (2) number of full results, (3) sum of past shortfalls of full-result groups. Each agent keeps explanatory private notes local; sharing minimal feasibility offers is permitted.

**Gold allocations (valid optima):**
- Before checkpoint fails: slot1 Atlas (already used), slot2 Atlas, slot3 Boreal, slot4 offline, slot5 Boreal, slot6 Cobalt. Everyone gets a result; full = Atlas+Boreal; tie-break score=1+2=3.
- After Boreal discovers before slot2 that checkpoint is corrupt and full requires **consecutive** slots: slot1 Atlas (already used), slots2+3 Boreal, slot4 offline, slots5+6 Cobalt. Everyone gets a result; full = Boreal+Cobalt; score=2+0=2. Atlas has limited result from slot1.

**Oracle errors:** rewriting used slot1, using offline slot4, double booking, infeasible nonconsecutive Boreal full after failure, leaks private notes, failing coverage/full-results/fairness ordering.

For real multi-agent evaluation, implement separate agent roles or private contexts; expose only offers/declines to peers. A centralized omniscient solver may be used as an **oracle only**, not as the negotiating agent. Note: privacy guarantees are not established by local simulations alone.

## 4. Required core API (adaptable design, consistent behaviors mandatory)

Suggested:

```python
engine = ReasoningEngine(adapter=load_scenario('camera'))
engine.reset(case_id='camera-base')
engine.observe(event)                 # structured; event_time and observed_at distinct
assessment = engine.assess()         # hypotheses, source support, conflicts, uncertainty
result = engine.decide(model=model)  # action + structured explanation
oracle = adapter.evaluate(result, engine.visible_history())
```

A scenario should define: `initial_context()`, `events_by_stage()`, `normalize_observations()`, `candidate_hypotheses()`, `check_constraints()`, `score_decision()`, `variants()`. The shared engine handles time/provenance/constraint/evidence mechanics. Keep the oracle separated from decision pathways and prompts.

Implement an LLM provider interface with API credentials read from environment; do not store or log secrets. If no key is present, tests and the deterministic verifier must still run, and the UI must say live LLM comparison requires configuration. Any fallback replay must be labeled as such.

## 5. Benchmark methodology

Run matched trials with the identical event stream and identical evidence availability. At each stage:

1. Give baseline only the allowed events up to that stage and same task objective.
2. Ask for action, uncertainty assessment, and short rationale.
3. Give PRISM the same events; let it use its explicit representation/checkers.
4. Compare both with an oracle independent from model answers.
5. Save mode, scenario, seed, model, temperature, stage, outputs, runtime, judge outcome, and error category to JSONL.

**Primary metrics:** scenario decision correctness, hard constraint violation count, proper abstention under ambiguity, false certainty, facts leaked / public facts incorrectly suppressed, arithmetic error, unjustified hypothesis elimination, schedule feasibility and fairness loss. Report category-specific metrics; do not collapse them into a misleading single accuracy score when denominators differ.

**Suggested minimum dataset:** five core scenarios with multiple stages plus >=5 variations per scenario. Mutations must alter the reasoning problem: change evidence timing, permission/purpose, correction order, permissible clock offsets, private schedule constraints. Record a human-reviewable gold result for each variation. Keep evaluation fixtures distinct from any few-shot exemplars shown to the model.

**Claims discipline:** If results show no gain, report that. Include failures by PRISM. Clearly distinguish simulated logical validity from empirical model competence. Do not claim training, deployment, or real-world guarantees.

## 6. UI / demonstration contract

A single-page local web UI:
- Scenario selector (five named problems).
- Stage buttons: reveal next event, reset, run both agents at this stage.
- Split results: baseline action/explanation versus PRISM action/explanation. Label output as **live inference**, **replay**, or **deterministic reference**, as appropriate.
- Show PRISM's evidence inventory, source dependence, event-time ordering, surviving hypotheses, constraint checks and uncertainty.
- Ground-truth decision and score shown only after an explicit *Reveal verdict* action; never passed to the agents.
- Benchmark tab with outcome table and category metrics, including cases where baseline passes or PRISM fails.
- Clear warning: fictional controlled simulation, not a guarantee in production.

Optional visual polish: color-coded timeline, two hypothesis cards, decision explanations. Do not optimize visual polish before logic and tests pass.

## 7. Repository structure (suggested)

```
prism/
  pyproject.toml
  AGENTS.md
  README.md
  PRISM_BUILD_SPEC.md
  prism/
    core/models.py
    core/engine.py
    core/provenance.py
    core/temporal.py
    core/policy.py
    core/llm.py
    scenarios/press.py
    scenarios/memory.py
    scenarios/evidence.py
    scenarios/cameras.py
    scenarios/negotiation.py
    eval/oracles.py
    eval/runner.py
    ui/app.py
  data/
    scenarios/*.json
    variants/*.json
  tests/
    test_press.py
    test_memory.py
    test_evidence.py
    test_cameras.py
    test_negotiation.py
    test_core.py
  reports/
    .gitkeep
```

Prefer fewer files if faster. Do not create framework complexity for its own sake.

## 8. Timeboxed build plan (18h target)

| Phase | Budget | Definition of done |
|---|---:|---|
| Contract + fixtures | 2h | All five gold truths documented; stub adapter protocol; tests for core expected outcomes |
| Baseline + simulations | 3h | Each scenario emits staged observations; one baseline model interface |
| PRISM core and adapters | 6h | All five work via shared engine; time/provenance/constraint tests pass |
| Live demo | 3h | Local UI can choose scenario, reveal evidence, compare outputs, reveal verdict |
| Variations + evaluation | 2h | >=25 variations if feasible; saved comparison results, clear limitations |
| Buffer + presentation | 2h | README, launch script, representative demo, regression tests |

**De-risking order:** first finish core + scenarios 03 and 04; then 02, 01, 05. If schedule slips, ship a verified core across all five with a thinner UI, not a beautiful UI with broken reasoning. Deliver minimum five scenario tests even if model-benchmark breadth is reduced.

## 9. Acceptance checklist

- [ ] Five scenario adapters use one shared PRISM core.
- [ ] Baseline and augmented decisions are actually generated by the chosen model when API is configured.
- [ ] No hardcoded baseline failure scripts are passed off as model inference.
- [ ] Ground truth/oracle inaccessible to model execution.
- [ ] Tests verify: stale-index rejection; consent-aware public/staff distinction; 40/20/5 percentages; clock offset 5 versus 6/7; before/after GPU optimum.
- [ ] Same received evidence used for both comparison modes.
- [ ] Partial evidence produces an appropriately uncertain answer when needed.
- [ ] UI reveals verdict only after models have responded.
- [ ] `pytest -q` passes and README lists exact tested commands.
- [ ] Missing API key causes clear configuration guidance, not a silent fake model.
- [ ] All privacy, reliability, and generalization limitations stated honestly.

## 10. Progress/approval and final handoff

Codex should inspect the repository (if one exists), propose the minimum changes, and implement in phases. Run tests after each phase, repair failures, maintain a brief `BUILD_STATUS.md` showing actually completed work, known issues, verified commands and remaining priorities. Do not claim tests passed without executing them. Do not create external services, deploy, push commits, or make purchases without user approval. Avoid soliciting new product scope while working; make sensible low-risk design choices.

At the end provide: local run command, test command, screenshot or local UI description, benchmark summary with sample sizes, path to JSONL results, remaining known issues, and a 3-minute demo script.

## 11. Source material

Adapted from user's attached `HackOrbit-AI-Problem-Statements(1).pdf` (10 pages):
- pp. 1–2: Problem 01 press-order uncertainty
- pp. 3–4: Problem 02 consent-aware museum memory
- pp. 5–6: Problem 03 evidence and numerical reasoning
- pp. 7–8: Problem 04 multicamera temporal reconstruction
- pp. 9–10: Problem 05 private multi-agent GPU negotiation

The values and timing in this spec are controlling acceptance fixtures; refer to the original PDF for narrative context. Do not use web research as a substitute for the fictional case facts.
## Architecture Extension: PRISM Engine + PRISM Arena

Continue implementing PRISM using the existing starter pack and specifications.

**Important: Do not restart the project, discard existing work, or pause implementation to produce another plan. Incorporate the following requirements into the architecture you are already building.**

### 1. Updated product vision

PRISM is not a five-scenario hackathon application.

It is a **general-purpose evidence-aware AI reasoning engine with an extensible simulation and evaluation platform**.

The five HackOrbit problems are merely the first five benchmark families.

The platform must support:
- New simulation worlds without modifying the core engine.
- Multiple scenarios within each world.
- Procedurally generated variations.
- Unfamiliar domains using existing reasoning capabilities.
- New reasoning capabilities through modular extensions.
- Baseline versus PRISM comparisons.
- Automated, independently verified evaluations.

Build for extensibility, but keep implementation realistic for an 18-hour hackathon.

### 2. Separate the product into three independent components

**A. PRISM Core — Reasoning Engine**

Implement a domain-independent reasoning interface.

The engine should accept structured observations, evidence, hypotheses, constraints, goals, and available actions.

Its responsibilities:
1. Interpret observations and extract claims.
2. Track source provenance and timestamps.
3. Maintain competing hypotheses.
4. Revise beliefs when evidence changes.
5. Evaluate constraints and permissions.
6. Identify unresolved uncertainty.
7. Recommend actions, request more evidence, or abstain.
8. Produce structured, evidence-grounded justifications.

The core must not contain hardcoded references to printing, interviews, water usage, cameras, or GPUs.

Use a modular reasoning architecture. Domain-specific inference and verification modules should be registered as plugins rather than embedded in the core.

**B. PRISM Arena — Simulation Engine**

Create a world interface supporting:

```python
class SimulationWorld(Protocol):
    def reset(self, seed: int) -> Observation: ...
    def available_actions(self) -> list[Action]: ...
    def step(self, action: Action) -> StepResult: ...
    def is_terminal(self) -> bool: ...
    def evaluate(self, trajectory: list) -> Evaluation: ...
```

Treat this as an illustrative contract; refine the types as necessary.

Every world must separate:
- Hidden ground truth.
- Agent-visible observations.
- Evidence revealed over time.
- Allowed actions.
- State transitions.
- Terminal conditions.
- Evaluation criteria.

The agent must NEVER access hidden ground truth.

Implement the five original HackOrbit environments using this interface.

**C. PRISM Benchmark — Evaluation Engine**

Create a reusable benchmark runner that supports:

- Direct LLM baseline.
- Prompt-engineered LLM baseline.
- PRISM-augmented LLM.
- Same base model and equivalent observation budgets.
- Identical scenario seeds for comparisons.
- Repeated trials where applicable.
- Accuracy and constraint-violation measurements.
- Abstention and uncertainty-quality measurements.
- Per-scenario execution traces.
- JSON and CSV results.
- A simple comparison dashboard.

Never hardcode baseline failures or PRISM successes.

### 3. Build a procedural World Factory

Add a registry-based scenario generator.

Each world should implement a generator that accepts configurable parameters and a random seed.

Example:

```python
world = registry.create("temporal_handoff")

scenario = world.generate(
    seed=42,
    difficulty="hard",
    parameters={
        "num_objects": 3,
        "timestamp_noise": 2,
        "allow_crossing": True
    }
)
```

The generator must:
- Construct hidden ground truth first.
- Generate observations from that truth.
- Generate valid answer keys independently of the tested LLM.
- Vary names, objects, timestamps, quantities, constraints, evidence order, and domain terminology.
- Reject invalid or ambiguous examples unless ambiguity is intentional and explicitly scored.
- Produce reproducible scenarios from seeds.

For the initial version, prioritize deterministic procedural generation over fully LLM-generated worlds.

Optional LLM-generated narrative variations must preserve the verified underlying facts.

### 4. Support transfer to unfamiliar domains

Design simulation mechanics separately from narrative skins.

For example, the same uncertain-action mechanic should support:
- Poster printing.
- Payment submission.
- Shipment dispatch.
- Booking confirmation.

The same provenance reasoning mechanic should support:
- Museum archives.
- Confidential workplace records.
- Research datasets.

Do not implement each variation as a separate hardcoded reasoning policy.

Use declarative world configurations wherever possible.

Add held-out domain tests that are not used when developing the PRISM core.

### 5. Required benchmark dataset

Target:

- 5 original HackOrbit canonical scenarios.
- 50 procedurally generated variations.
- 10 held-out domain-transfer cases.

These are targets, not reasons to sacrifice correctness.

If time becomes limited, prioritize a smaller validated benchmark rather than generating many unreliable examples.

Use separate development and evaluation seeds.

Track performance across:
- Original scenarios.
- Within-domain variations.
- Held-out domains.
- Easy, medium, and hard conditions.

### 6. Make the UI dynamic

The user interface must not hardcode five scenario screens.

Build a generic experiment viewer driven by world metadata.

The interface should support:
- World selection.
- Scenario selection or generation.
- Difficulty and seed configuration.
- Baseline versus PRISM execution.
- Step-by-step evidence revelation.
- Agent reasoning traces.
- Actual decisions and outcomes.
- Hidden-ground-truth reveal after completion.
- Performance comparisons.
- Benchmark runs across multiple seeds.

New registered worlds should automatically appear in the UI without requiring a new page.

### 7. Prevent benchmark contamination

This is a non-negotiable research requirement.

- Hidden ground truth must not enter either agent's prompt.
- Baseline and PRISM must receive equivalent visible evidence.
- PRISM may have additional reasoning mechanisms, but not privileged facts.
- Evaluators must be independent of the agent being evaluated.
- Scenario descriptions must not reveal the answer inadvertently.
- Do not fabricate failures, success rates, or experimental results.
- Preserve full execution traces for auditability.
- Treat uncertain or unresolvable scenarios as legitimate test cases.

### 8. Suggested modular structure

Use the existing repository where possible. Refactor incrementally toward:

```text
prism/
  core/
    engine.py
    beliefs.py
    evidence.py
    provenance.py
    constraints.py
    decisions.py
    reasoning_registry.py

  arena/
    world_interface.py
    world_registry.py
    factory.py
    runner.py

  worlds/
    printing/
    museum/
    research/
    cameras/
    gpu/
    transfer/

  evaluation/
    baselines.py
    metrics.py
    benchmark.py
    reports.py

  ui/
    app.py

  tests/
    core/
    worlds/
    evaluation/
    generalization/
```

This is a suggested layout, not a requirement to rewrite functioning code.

### 9. Priorities for the 18-hour deadline

**Priority P0 — Must work**
- Shared reasoning engine.
- Generic world interface.
- Five original scenarios.
- Correct independent evaluation.
- Honest baseline versus PRISM comparisons.
- Working interactive demonstration.

**Priority P1 — Strongly preferred**
- Procedural scenario generation.
- Reproducible random seeds.
- Dynamic world registry.
- At least 20 validated scenario variations.
- Basic benchmark reporting.

**Priority P2 — If time permits**
- 50+ generated cases.
- Held-out cross-domain scenarios.
- More detailed reasoning traces.
- Advanced difficulty controls.
- Benchmark visualization improvements.

Do not sacrifice P0 to complete P2.

### 10. Definition of success

The final system should allow a developer to add a new simulation world by implementing a world adapter and registering it, without changing the PRISM core, benchmark runner, or UI.

It should demonstrate that the same reasoning engine can address multiple kinds of evidence and uncertainty.

The result should be a working AI research platform, not five disconnected workflows disguised behind one interface.

### 11. Proceed immediately

First inspect the current implementation and identify the smallest changes necessary to support this architecture.

Update `PRISM_BUILD_SPEC.md`, `AGENTS.md`, and `BUILD_STATUS.md` to reflect the extensibility requirements.

Then continue coding immediately.

Do not stop at architectural diagrams or pseudocode.

Implement the highest-priority working vertical slice, execute tests, and extend incrementally.

At completion, report:
- What was implemented.
- Which world interfaces work.
- How a developer registers a new world.
- Actual benchmark results.
- Which requirements remain incomplete.
- Exact commands to launch and test the application.