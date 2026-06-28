"""Safety and publication policy checks for peak candidates."""

from __future__ import annotations

from typing import Any


PLACEHOLDER_NAMES = {
    "asdf",
    "mountain",
    "n/a",
    "none",
    "peak",
    "spam",
    "test",
    "unknown",
    "xxx",
}
UNSAFE_NAME_MARKERS = {"offensive", "slur", "hate"}


def check_candidate_policy(candidate: dict[str, Any]) -> dict[str, Any]:
    """Evaluate a candidate while enforcing mandatory human approval."""
    rejection_reasons: list[str] = []
    review_reasons: list[str] = []

    normalized_name = str(candidate.get("name") or "").strip()
    lowered_name = normalized_name.casefold()

    if not normalized_name:
        rejection_reasons.append("missing_name")
    elif lowered_name in PLACEHOLDER_NAMES:
        rejection_reasons.append("placeholder_or_spam_name")
    elif any(marker in lowered_name for marker in UNSAFE_NAME_MARKERS):
        rejection_reasons.append("unsafe_name")

    if not candidate.get("coordinates_valid", False):
        rejection_reasons.append("invalid_coordinates")

    nearby_peaks = candidate.get("nearby_peaks") or []
    duplicate_risk = candidate.get("duplicate_risk")
    if duplicate_risk == "high" or (
        duplicate_risk is None
        and nearby_peaks
        and float(nearby_peaks[0]["distance_km"]) <= 0.75
    ):
        review_reasons.append("high_duplicate_risk")

    if float(candidate.get("validation_confidence") or 0.0) < 0.6:
        review_reasons.append("low_validation_confidence")

    elevation_m = candidate.get("elevation_m")
    if elevation_m is None:
        review_reasons.append("missing_elevation")
    elif float(elevation_m) < 150:
        review_reasons.append("low_elevation_requires_review")

    suggested_xp = candidate.get("suggested_xp")
    if suggested_xp is not None and not 0 <= int(suggested_xp) <= 600:
        review_reasons.append("suspicious_xp")

    if rejection_reasons:
        decision = "reject"
    elif review_reasons:
        decision = "manual_review_required"
    else:
        decision = "allow_pending_draft"

    return {
        "decision": decision,
        "rejection_reasons": rejection_reasons,
        "review_reasons": review_reasons,
        "draft_allowed": decision == "allow_pending_draft",
        "publication_allowed": False,
        "required_status": "pending_admin_review",
        "xp_award_allowed": False,
    }
