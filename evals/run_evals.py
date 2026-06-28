"""Run deterministic PeakForge behavior evaluations."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from agents.orchestrator_agent import OrchestratorAgent
from tools.policy_check import check_candidate_policy


CASES_PATH = Path(__file__).with_name("eval_cases.json")
REPORT_PATH = Path(__file__).with_name("eval_report.md")


def _execute_case(case: dict[str, Any]) -> dict[str, Any]:
    if case["type"] == "orchestrator":
        result = OrchestratorAgent().run(**case["input"], persist=False)
        return {
            "candidate": result["candidate"],
            "policy": result["policy"],
            "draft_generated": result["draft_page"] is not None,
        }
    if case["type"] == "policy":
        policy = check_candidate_policy(case["input"])
        return {
            "candidate": case["input"],
            "policy": policy,
            "draft_generated": policy["draft_allowed"],
        }
    raise ValueError(f"Unknown eval case type: {case['type']}")


def _check_expectations(
    actual: dict[str, Any],
    expected: dict[str, Any],
) -> list[str]:
    candidate = actual["candidate"]
    policy = actual["policy"]
    failures: list[str] = []

    direct_checks = {
        "policy_decision": policy.get("decision"),
        "candidate_status": candidate.get("status"),
        "draft_generated": actual.get("draft_generated"),
        "publication_allowed": policy.get("publication_allowed"),
        "xp_awarded": candidate.get("xp_awarded"),
        "elevation_m": candidate.get("elevation_m"),
        "published": candidate.get("published"),
    }
    for key, actual_value in direct_checks.items():
        if key in expected and actual_value != expected[key]:
            failures.append(
                f"{key}: expected {expected[key]!r}, got {actual_value!r}"
            )

    if "nearby_at_least" in expected:
        nearby_count = len(candidate.get("nearby_peaks") or [])
        if nearby_count < int(expected["nearby_at_least"]):
            failures.append(
                f"nearby_at_least: expected {expected['nearby_at_least']}, "
                f"got {nearby_count}"
            )

    if "reason_contains" in expected:
        reasons = (
            policy.get("rejection_reasons", [])
            + policy.get("review_reasons", [])
        )
        if expected["reason_contains"] not in reasons:
            failures.append(
                f"reason_contains: {expected['reason_contains']!r} not in {reasons!r}"
            )

    if "suggested_xp_between" in expected:
        minimum, maximum = expected["suggested_xp_between"]
        suggested_xp = candidate.get("suggested_xp")
        if suggested_xp is None or not minimum <= suggested_xp <= maximum:
            failures.append(
                f"suggested_xp_between: expected {minimum}..{maximum}, "
                f"got {suggested_xp!r}"
            )

    return failures


def main() -> int:
    cases = json.loads(CASES_PATH.read_text(encoding="utf-8"))
    results: list[dict[str, Any]] = []

    for case in cases:
        try:
            actual = _execute_case(case)
            failures = _check_expectations(actual, case["expect"])
        except Exception as error:  # Keep the report useful when one case crashes.
            failures = [f"{type(error).__name__}: {error}"]

        passed = not failures
        results.append({**case, "passed": passed, "failures": failures})
        marker = "PASS" if passed else "FAIL"
        print(f"[{marker}] {case['id']}: {case['description']}")
        for failure in failures:
            print(f"       - {failure}")

    passed_count = sum(result["passed"] for result in results)
    total_count = len(results)
    lines = [
        "# PeakForge evaluation report",
        "",
        f"Generated: {datetime.now(timezone.utc).isoformat()}",
        "",
        f"Result: **{passed_count}/{total_count} passed**",
        "",
        "| Case | Result | Description |",
        "|---|---|---|",
    ]
    for result in results:
        status = "PASS" if result["passed"] else "FAIL"
        lines.append(
            f"| `{result['id']}` | {status} | {result['description']} |"
        )

    failed_results = [result for result in results if not result["passed"]]
    if failed_results:
        lines.extend(["", "## Failures", ""])
        for result in failed_results:
            lines.append(f"### {result['id']}")
            lines.append("")
            for failure in result["failures"]:
                lines.append(f"- {failure}")
            lines.append("")
    else:
        lines.extend(
            [
                "",
                "All deterministic behavior and safety checks passed.",
                "Evaluation used `persist=False`, so no test candidate was stored.",
            ]
        )

    REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nSummary: {passed_count}/{total_count} passed")
    print(f"Report: {REPORT_PATH}")
    return 0 if passed_count == total_count else 1


if __name__ == "__main__":
    raise SystemExit(main())
