# Google x Kaggle Capstone Mapping

This document maps PeakForge Agents to the main concepts from the Google x Kaggle AI Agents: Intensive Vibe Coding Course.

PeakForge is a local capstone prototype that demonstrates an agentic workflow for safely validating and enriching user-submitted hiking peak candidates before they can be considered for publication in a gamified hiking app.

---

## Capstone requirement summary

| Requirement / expectation | PeakForge implementation |
|---|---|
| Real-world use case | User-submitted hiking peaks for a gamified hiking app. |
| Agentic workflow | Multi-step candidate validation and review pipeline. |
| At least three course concepts | Agent orchestration, tools, skills, evaluation, safety, human-in-the-loop, spec-driven development. |
| Safe prototype | Local JSON data only; no production credentials, publication, or real XP awards. |
| Evaluation | Deterministic eval suite with 9 passing cases. |
| Human review | All accepted candidates require administrator review. |

---

## Course concept mapping

| Course concept | PeakForge implementation | Evidence in repository |
|---|---|---|
| Agent orchestration | `OrchestratorAgent` coordinates the full candidate-review pipeline. | `agents/orchestrator_agent.py` |
| Specialized agents | Geo validation, enrichment, and safety review are separated into focused agents. | `agents/geo_validation_agent.py`, `agents/enrichment_agent.py`, `agents/safety_review_agent.py` |
| Tool use | The workflow calls deterministic local tools for distance, lookup, elevation, XP, policy, and page generation. | `tools/` |
| Tool grounding | Candidate decisions are based on local tool results rather than invented peak metadata. | `data/existing_peaks.json`, `tools/peak_database.py`, `tools/elevation.py` |
| Multi-step state transformation | A submission becomes a structured candidate, policy result, draft page, and pending artifact. | `agents/orchestrator_agent.py`, `data/pending_peaks.json`, `generated_pages/` |
| Agent Skills | Three `SKILL.md` files document reusable procedures for validation, scoring, and draft generation. | `.agent/skills/` |
| Spec-driven development | Requirements, schema, workflow, policy, XP rules, and eval plan are documented before production integration. | `spec/` |
| Safety guardrails | Policy blocks direct publication, XP awards, unsafe names, invalid coordinates, duplicate drafts, and low-confidence outputs. | `tools/policy_check.py`, `spec/peak_candidate_policy.md` |
| Human-in-the-loop | Every non-rejected candidate remains pending administrator review. | UI status, policy result, `pending_admin_review` |
| Evaluation | A deterministic runner checks success, rejection, duplicate, blocked-draft, and never-publish paths. | `evals/eval_cases.json`, `evals/run_evals.py`, `evals/eval_report.md` |
| Observable workflow | The UI shows a workflow/tool trajectory so reviewers can inspect what happened step by step. | `app.py`, orchestrator output |
| Safe local sandbox | The prototype does not use production credentials, external services, Supabase writes, real accounts, or real XP. | `README.md`, local JSON architecture |

---

## Day-by-day course mapping

### Day 1: The New SDLC with Vibe Coding

PeakForge demonstrates the shift from a one-shot coding prompt to a structured agentic workflow.

Applied ideas:

- the project is organized around intent, workflow, and validation rather than only UI code;
- the `spec/` folder defines behavior, policy, data schema, XP rules, and evaluation expectations;
- the Streamlit app exposes the workflow instead of hiding the logic behind one AI response;
- the project is designed as a controlled prototype rather than a production system.

Relevant files:

- `spec/product_brief.md`
- `spec/workflow.md`
- `spec/data_schema.md`
- `README.md`

---

### Day 2: Agent Tools and Interoperability

PeakForge uses a tool layer to give the agentic workflow reliable actions.

Applied ideas:

- distance calculation is deterministic;
- known peaks are read from local JSON data;
- mock elevation is produced through a controlled tool;
- suggested XP is calculated by a formula, not invented by a model;
- policy review is a tool-backed safety gate;
- page generation is a controlled artifact-generation step.

Relevant files:

- `tools/distance.py`
- `tools/peak_database.py`
- `tools/elevation.py`
- `tools/xp_calculator.py`
- `tools/policy_check.py`
- `tools/page_generator.py`

Future extension:

- the local tool layer could be wrapped as an MCP server after the prototype is stable;
- a production version could expose read-only geospatial tools and a separate reviewed write path.

---

### Day 3: Agent Skills

PeakForge includes reusable skill instructions for repeated domain procedures.

Applied ideas:

- validation, XP scoring, and page generation are documented as reusable playbooks;
- each skill describes when it should be used and what invariants must be preserved;
- future model-backed agents could load these instructions on demand.

Relevant files:

- `.agent/skills/validating-peak-candidates/SKILL.md`
- `.agent/skills/scoring-hiking-peaks/SKILL.md`
- `.agent/skills/generating-peak-pages/SKILL.md`

---

### Day 4: Security and Evaluation

PeakForge is built around safety gates and deterministic evaluations.

Applied ideas:

- user-submitted coordinates and names are treated as untrusted input;
- invalid coordinates are rejected;
- missing or unsafe names are rejected;
- duplicate-risk candidates are held for review and draft generation is blocked;
- suspicious XP outputs are held for review;
- publication and XP awards are always blocked in the prototype;
- raw JSON and workflow trajectory are available for inspection;
- evaluations verify both allowed and blocked behavior.

Relevant files:

- `tools/policy_check.py`
- `evals/eval_cases.json`
- `evals/run_evals.py`
- `evals/eval_report.md`
- `app.py`

---

### Day 5: Spec-Driven Production Grade Development

PeakForge treats the spec and policy documents as the source of truth for the prototype.

Applied ideas:

- the project documents behavior before claiming production readiness;
- the current app is explicitly local and non-destructive;
- policy is separated from UI presentation;
- publication and XP awards are separated from candidate creation;
- limitations and future production requirements are documented.

Relevant files:

- `spec/peak_candidate_policy.md`
- `spec/xp_formula.md`
- `spec/eval_plan.md`
- `README.md`

---

## What is intentionally not implemented

| Not implemented | Reason |
|---|---|
| Real Supabase writes | Avoids production side effects during capstone review. |
| Real XP awards | XP should only be awarded after peak approval and real hike verification. |
| Automatic publication | User submissions require human review. |
| Real elevation API | The prototype remains offline, deterministic, and easy to run. |
| Real weather API | Weather binding is future integration work, not required for the safe validation pipeline. |
| Auth/user accounts | The capstone focuses on agent workflow, not account infrastructure. |
| Full map UI | Coordinates are enough to demonstrate the candidate-review pipeline. |
| Cloud deployment | Local reproducibility is prioritized over infrastructure complexity. |

---

## Summary

PeakForge Agents demonstrates how a raw user map click can become a safe, reviewable hiking peak candidate through:

1. structured agent orchestration;
2. deterministic tool use;
3. reusable skill instructions;
4. safety policy gates;
5. human administrator approval;
6. evaluation coverage;
7. spec-driven documentation.

The result is a focused capstone prototype that can later evolve into a real Hiking Summit feature without giving the agent unsafe production authority.
