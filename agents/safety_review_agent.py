"""Safety and policy review agent."""

from __future__ import annotations

from typing import Any

from tools.policy_check import check_candidate_policy


class SafetyReviewAgent:
    """Apply deterministic policy rules before persistence or page generation."""

    def run(self, candidate: dict[str, Any]) -> dict[str, Any]:
        return check_candidate_policy(candidate)
