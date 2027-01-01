# AGENTS.md — PRISM repository guide

## Goal
Build a single reusable AI reasoning prototype covering the five HackOrbit simulations. See `PRISM_BUILD_SPEC.md` for scenario truths, acceptance criteria, and exclusions.

## Rules
- Do **not** hardcode incorrect baseline outputs or imply replay outputs are fresh model inference.
- Do **not** expose hidden gold-standard/oracle outcomes to baseline or augmented model prompts.
- Preserve the exact fictional constraints, numbers, timestamps, and permissions in the spec.
- Keep domain-specific verification tools small and explicit. Reuse the shared core for evidence, timing, provenance, hypotheses, constraints, decisions, and explanations.
- The baseline and PRISM runs must see the same observation stages and use the same underlying model settings. Document any differences in supporting tools and calls.
- No real-world orders/payments, model training, deployments, external data transfers, or pushes without approval.
- Never commit secrets. Configure model access through environment variables.
- If you cannot verify a claim or run a command, say so. Never invent benchmark improvements.

## Workflow
1. Inspect repository, read only relevant spec sections, and outline incremental milestones.
2. Implement the smallest runnable vertical slice and tests before expanding.
3. Run `pytest -q` after code changes where practical; if it fails, diagnose and fix.
4. Update `BUILD_STATUS.md` with observed progress and validation results.
5. Prioritize the five truthful simulations and reasoning core above UI polish.
6. For final handoff provide exact launch/test commands, benchmark sample counts and limitations.

## Target tech (adjust if repository already uses a suitable stack)
- Python 3.11+, Pydantic/standard dataclasses, pytest, Gradio for demo.
- One configurable LLM provider via environment variables; no hardcoded model name required.
- JSON/JSONL fixtures and results; avoid databases and infrastructure.

## Completion
Check acceptance checklist in `PRISM_BUILD_SPEC.md`. Verification is not complete until commands were executed and outputs inspected.

## Architecture extension
Use the registry for world adapters, generators and independent judges. Core, benchmark and UI must accept new registrations without domain edits. Agents receive only current observations. Keep procedural seeds, split and difficulty in audit records, exclude held-out narratives from development and distinguish deterministic verification from live inference.
