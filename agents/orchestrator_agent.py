"""Deterministic multi-agent workflow for peak candidate review."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4

from agents.enrichment_agent import EnrichmentAgent
from agents.geo_validation_agent import GeoValidationAgent
from agents.safety_review_agent import SafetyReviewAgent
from tools.page_generator import generate_peak_page, save_peak_page
from tools.peak_database import append_pending_candidate


class OrchestratorAgent:
    """Coordinate validation, enrichment, review, drafting, and pending storage."""

    def __init__(
        self,
        geo_agent: GeoValidationAgent | None = None,
        enrichment_agent: EnrichmentAgent | None = None,
        safety_agent: SafetyReviewAgent | None = None,
    ) -> None:
        self.geo_agent = geo_agent or GeoValidationAgent()
        self.enrichment_agent = enrichment_agent or EnrichmentAgent()
        self.safety_agent = safety_agent or SafetyReviewAgent()

    def run(
        self,
        name: str,
        latitude: float | str,
        longitude: float | str,
        user_note: str = "",
        *,
        persist: bool = True,
        pending_path: Path | None = None,
    ) -> dict[str, Any]:
        """Run the complete candidate workflow."""
        candidate_id = f"peak-{uuid4().hex[:10]}"
        geo_result = self.geo_agent.run(name, latitude, longitude, user_note)
        candidate = {
            "candidate_id": candidate_id,
            "submitted_at": datetime.now(timezone.utc).isoformat(),
            **geo_result,
        }
        candidate.update(self.enrichment_agent.run(candidate))

        policy = self.safety_agent.run(candidate)
        candidate["policy"] = policy
        candidate["status"] = (
            "rejected" if policy["decision"] == "reject" else "pending_admin_review"
        )
        candidate["published"] = False

        draft_page: str | None = None
        draft_page_path: str | None = None
        if policy["draft_allowed"]:
            draft_page = generate_peak_page(candidate)

        saved = False
        pending_storage_path = (
            str(pending_path)
            if pending_path is not None
            else "data/pending_peaks.json"
        )
        if persist and policy["decision"] != "reject":
            if pending_path is None:
                append_pending_candidate(candidate)
            else:
                append_pending_candidate(candidate, pending_path)
            saved = True

            if draft_page is not None:
                page_path = save_peak_page(draft_page, candidate_id)
                draft_page_path = str(page_path)

        if policy["decision"] == "reject":
            allowed_next_step = (
                "Correct the rejected fields and submit a new candidate."
            )
        elif policy["decision"] == "manual_review_required":
            allowed_next_step = (
                "An administrator reviews the pending candidate and resolves "
                "the flagged reasons."
            )
        else:
            allowed_next_step = (
                "An administrator reviews the pending candidate and its draft. "
                "Publication remains a separate, unavailable action."
            )

        workflow_steps = [
            {
                "name": "Input normalized",
                "status": "completed",
                "detail": "Name, coordinates, and note were normalized.",
            },
            {
                "name": "Coordinates validated",
                "status": (
                    "completed" if candidate["coordinates_valid"] else "failed"
                ),
                "detail": (
                    "Coordinates are within valid global ranges."
                    if candidate["coordinates_valid"]
                    else "Coordinates could not be validated."
                ),
            },
            {
                "name": "Nearby peaks searched",
                "status": (
                    "completed" if candidate["coordinates_valid"] else "skipped"
                ),
                "detail": (
                    f"Found {len(candidate['nearby_peaks'])} peak(s) within 5 km; "
                    f"duplicate risk is {candidate['duplicate_risk']}."
                    if candidate["coordinates_valid"]
                    else "Search skipped because coordinates were invalid."
                ),
            },
            {
                "name": "Elevation estimated",
                "status": (
                    "completed"
                    if candidate["elevation_m"] is not None
                    else "unavailable"
                ),
                "detail": (
                    f"Mock elevation estimate: {candidate['elevation_m']} m."
                    if candidate["elevation_m"] is not None
                    else "No mock elevation estimate was available."
                ),
            },
            {
                "name": "Suggested XP calculated",
                "status": (
                    "completed"
                    if candidate["suggested_xp"] is not None
                    else "unavailable"
                ),
                "detail": (
                    f"Suggested {candidate['suggested_xp']} XP; awarded XP remains 0."
                    if candidate["suggested_xp"] is not None
                    else "XP could not be calculated without elevation."
                ),
            },
            {
                "name": "Policy checked",
                "status": "completed",
                "detail": f"Decision: {policy['decision']}.",
            },
            {
                "name": "Draft page",
                "status": "generated" if draft_page is not None else "blocked",
                "detail": (
                    "A local Markdown draft was generated."
                    if draft_page is not None
                    else "Draft generation was blocked by policy."
                ),
            },
            {
                "name": "Pending candidate saved",
                "status": (
                    "completed"
                    if saved
                    else ("skipped" if not persist else "blocked")
                ),
                "detail": (
                    f"Saved to {pending_storage_path}."
                    if saved
                    else (
                        "Persistence was disabled for this run."
                        if not persist
                        else "Rejected candidates are not saved."
                    )
                ),
            },
        ]

        return {
            "candidate": candidate,
            "policy": policy,
            "draft_page": draft_page,
            "draft_page_path": draft_page_path,
            "saved": saved,
            "pending_storage_path": pending_storage_path,
            "allowed_next_step": allowed_next_step,
            "workflow_steps": workflow_steps,
        }
