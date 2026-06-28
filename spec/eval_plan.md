# Evaluation plan

## Method

This version has deterministic agents and tools, so code-based assertions are
the most reliable evaluation method. `evals/run_evals.py` loads JSON cases,
runs either the orchestrator or policy checker, prints pass/fail results, and
rewrites `evals/eval_report.md`.

## Required coverage

- valid new local peak;
- likely duplicate near an existing peak;
- invalid coordinates;
- missing name;
- low elevation;
- suspiciously high XP;
- missing elevation;
- generated page blocked when policy fails;
- never-publish and never-award invariants.

## Success criteria

- All cases pass.
- No eval submission is persisted.
- Rejected inputs have no draft.
- Review-required inputs have no draft.
- Allowed inputs remain pending and unpublished.
- Suggested XP stays deterministic and bounded.

## Future model-backed evaluation

If language-model agents are introduced, add trace capture and rubric-based
evaluation for task success, tool-use quality, trajectory quality, grounding,
response quality, and safety. Deterministic policy tests should remain as a
non-negotiable regression layer.
