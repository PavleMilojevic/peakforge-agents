# PeakForge Agents

**PeakForge Agents** is a Google x Kaggle AI Agents Capstone prototype for safely processing user-submitted hiking peak candidates before they can enter a gamified hiking app.

In the future Hiking Summit app, a user should be able to click a location on a map and suggest a local summit. This prototype demonstrates the safer version of that workflow: the click does **not** create a real peak, publish a page, or award XP. Instead, the system creates a reviewed candidate, validates it, checks for duplicate peaks, estimates local mock elevation, calculates suggested XP, applies policy gates, optionally generates a draft peak page, and keeps the result behind human administrator approval.

This repository is intentionally local, deterministic, and safe to inspect. It uses no production credentials, no external APIs, no Supabase writes, no real user accounts, no real XP awards, and no automatic publication.

---

## Why this is an agentic workflow

PeakForge is not a one-shot chatbot. It is a small agentic pipeline:

```text
user submission
  -> input normalization
  -> coordinate validation
  -> nearby peak lookup
  -> mock elevation estimate
  -> deterministic XP scoring
  -> enrichment and draft metadata
  -> safety/policy review
  -> draft page generation or blocking
  -> pending queue persistence
  -> human administrator review
```

The system uses a coordinator agent, specialist agents, local tools, reusable skill instructions, policy gates, and deterministic evaluations. The goal is to demonstrate an inspectable agent workflow that could later be connected to real Hiking Summit infrastructure.

---

## Run locally

Python 3.10 or newer is recommended.

Create and activate a virtual environment:

```bash
python -m venv .venv
```

On Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Run the Streamlit app:

```bash
python -m streamlit run app.py
```

The app includes an optional map picker. Click the map to populate latitude and
longitude, or type coordinates manually if you prefer. The map uses a no-secret
OpenStreetMap tile layer for local demos; no API key is required.

Run the deterministic evaluation suite:

```bash
python evals/run_evals.py
```

The evaluation runner prints each result and rewrites `evals/eval_report.md`.

---

## Project structure

```text
Peakforge/
├── app.py
├── README.md
├── requirements.txt
├── .agent/
│   └── skills/
│       ├── generating-peak-pages/
│       ├── scoring-hiking-peaks/
│       └── validating-peak-candidates/
├── agents/
│   ├── enrichment_agent.py
│   ├── geo_validation_agent.py
│   ├── orchestrator_agent.py
│   └── safety_review_agent.py
├── data/
│   ├── existing_peaks.json
│   ├── pending_peaks.json
│   └── sample_submissions.json
├── demo/
│   └── demo_script.md
├── evals/
│   ├── eval_cases.json
│   ├── eval_report.md
│   └── run_evals.py
├── generated_pages/
├── spec/
│   ├── capstone_mapping.md
│   ├── data_schema.md
│   ├── eval_plan.md
│   ├── peak_candidate_policy.md
│   ├── product_brief.md
│   ├── workflow.md
│   └── xp_formula.md
└── tools/
    ├── distance.py
    ├── elevation.py
    ├── page_generator.py
    ├── peak_database.py
    ├── policy_check.py
    └── xp_calculator.py
```

---

## Architecture

The Streamlit interface calls `OrchestratorAgent`, which coordinates the workflow and returns a structured result for the UI.

### Agents

1. **`OrchestratorAgent`**
   - Coordinates the full candidate-review workflow.
   - Calls specialist agents and local tools.
   - Generates the final response, workflow trajectory, draft page status, and persistence result.

2. **`GeoValidationAgent`**
   - Normalizes submitted input.
   - Validates latitude and longitude.
   - Searches local known peaks.
   - Classifies duplicate risk.

3. **`EnrichmentAgent`**
   - Gets the mock elevation estimate.
   - Calculates deterministic suggested XP.
   - Adds candidate metadata needed for a draft page.

4. **`SafetyReviewAgent`**
   - Applies policy rules.
   - Decides whether the candidate is rejected, held for manual review, or allowed to receive a draft.
   - Blocks publication and XP awards by design.

The implementation uses ordinary Python classes rather than a hosted model or cloud agent SDK. This keeps the capstone behavior repeatable, inspectable, and safe to demonstrate. The same contracts could later be backed by ADK agents, MCP tools, or production services.

---

## Local tools

The project uses deterministic local tools so the workflow can be verified without network calls:

| Tool | Purpose |
|---|---|
| `tools/distance.py` | Haversine distance calculation between coordinates. |
| `tools/peak_database.py` | Reads known peaks, finds nearby peaks, and appends pending candidates. |
| `tools/elevation.py` | Bounded deterministic mock elevation surface. Every output is labeled as a mock estimate. |
| `tools/xp_calculator.py` | Transparent suggested-XP calculation. XP is suggested only, never awarded. |
| `tools/policy_check.py` | Safety, rejection, review, and draft-generation gates. |
| `tools/page_generator.py` | Generates a local Markdown draft page when policy allows it. |

---

## Reusable Agent Skills

The `.agent/skills/` folder documents repeatable procedures that a future model-backed agent could load on demand:

- `validating-peak-candidates/SKILL.md`
- `scoring-hiking-peaks/SKILL.md`
- `generating-peak-pages/SKILL.md`

These skills define when to use each procedure, what tools to call, what invariants to preserve, and what output shape to return.

---

## Safety and human-in-the-loop design

PeakForge treats every submission as untrusted.

Core safety invariants:

- a map click never directly creates a published peak;
- no production database is modified;
- no real user XP is awarded;
- `xp_awarded` remains `0`;
- publication is always blocked in this prototype;
- accepted candidates remain `pending_admin_review`;
- duplicate candidates can be saved for admin review, but their draft generation is blocked;
- rejected candidates are not added to the pending queue;
- final publication would require a separate human administrator action in a future production version.

These rules are implemented in `tools/policy_check.py` and described in `spec/peak_candidate_policy.md`.

---

## Streamlit review interface

The UI shows:

- an optional map-click coordinate picker;
- candidate status;
- mock elevation;
- suggested XP;
- coordinate confidence;
- duplicate risk;
- draft permission;
- publication permission;
- XP award permission;
- policy decision;
- review and rejection reasons;
- nearby known peaks;
- workflow/tool trajectory;
- generated draft peak page when allowed;
- raw debug JSON in optional expanders.

The UI is designed to make the agent workflow visible rather than hiding it behind a single answer.

---

## Evaluation

`evals/eval_cases.json` contains deterministic cases covering:

- valid new local peak;
- duplicate near an existing peak;
- invalid coordinates;
- missing name;
- low elevation;
- suspiciously high XP;
- missing elevation;
- blocked page generation when policy fails;
- never-publish / never-award invariant.

Run:

```bash
python evals/run_evals.py
```

Expected result:

```text
9/9 passed
```

The suite uses `persist=False`, so test runs do not write test candidates into the pending queue.

Because this prototype is deterministic and not model-backed, the current evaluation focuses on workflow behavior, policy outcomes, persistence behavior, and safety invariants. A future model-backed version should add evaluations for response quality, tool trajectory, grounding, hallucination resistance, and prompt-injection behavior.

---

## Google x Kaggle course concept mapping

This project demonstrates:

- agent orchestration through a coordinator and specialist agents;
- tool use for geospatial lookup, mock elevation, XP scoring, policy review, and page generation;
- reusable Agent Skills for repeatable workflows;
- spec-driven development through the `spec/` folder;
- safety guardrails and human-in-the-loop approval;
- deterministic evaluation and failure reporting;
- a local prototype that can later evolve toward production services.

See `spec/capstone_mapping.md` for the detailed mapping.

---

## Demo scenarios

Recommended demo flow:

1. **Valid local candidate**
   - Shows a pending candidate, mock elevation, suggested XP, low duplicate risk, generated draft page, and blocked publication/XP award.

2. **Duplicate candidate**
   - Shows a nearby existing peak, high duplicate risk, manual review, blocked draft generation, and blocked publication/XP award.

3. **Invalid candidate**
   - Shows rejection, unavailable elevation/XP, blocked draft generation, and no pending persistence.

4. **Evaluation suite**
   - Run `python evals/run_evals.py` and show the generated report.

---

## Limitations

This is a capstone prototype, not a production geospatial system.

Current limitations:

- elevation is a local mock estimate, not topographic evidence;
- duplicate detection uses distance only;
- there is no real terrain model;
- there is no trail-access validation;
- there is no land-ownership or protected-area check;
- there is no identity system;
- there is no real moderation queue;
- there is no production audit log;
- no external weather or mapping API is used;
- no real Hiking Summit database is modified.

---

## Future Hiking Summit integration

A future production version could:

- replace local JSON data with a reviewed database workflow;
- read known peaks from Hiking Summit storage;
- use trusted elevation and topographic data;
- compare candidate names, prominence, and nearby terrain features;
- attach map evidence and optional user photos;
- add abuse/spam detection;
- expose an admin approval dashboard;
- store audit logs;
- connect approved peaks to the real Hiking Summit peak page system;
- keep publication and XP awards as separate privileged actions requiring explicit human approval.

The intended production flow would be:

```text
Hiking Summit map click
  -> PeakForge validation service
  -> pending_peaks table
  -> admin review
  -> approved peak publication
  -> later user hike verification
  -> XP award
```

Publication and XP awards should remain separate actions.
