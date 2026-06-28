"""Geographic normalization and duplicate-risk agent."""

from __future__ import annotations

import math
from typing import Any

from tools.peak_database import find_nearby_peaks


def classify_duplicate_risk(nearby_peaks: list[dict[str, Any]]) -> str:
    """Classify distance-based duplicate risk without changing policy thresholds."""
    if not nearby_peaks:
        return "low"

    nearest_distance_km = float(nearby_peaks[0]["distance_km"])
    if nearest_distance_km <= 0.75:
        return "high"
    if nearest_distance_km <= 2.0:
        return "medium"
    return "low"


class GeoValidationAgent:
    """Normalize candidate input and validate its geographic signals."""

    def run(
        self,
        name: str,
        latitude: float | str,
        longitude: float | str,
        user_note: str = "",
    ) -> dict[str, Any]:
        normalized_name = " ".join(str(name or "").split())
        normalized_note = " ".join(str(user_note or "").split())[:500]

        try:
            normalized_latitude = float(latitude)
            normalized_longitude = float(longitude)
            coordinates_valid = (
                math.isfinite(normalized_latitude)
                and math.isfinite(normalized_longitude)
                and -90 <= normalized_latitude <= 90
                and -180 <= normalized_longitude <= 180
            )
        except (TypeError, ValueError):
            normalized_latitude = None
            normalized_longitude = None
            coordinates_valid = False

        nearby_peaks: list[dict[str, Any]] = []
        confidence = 0.0
        if coordinates_valid:
            assert normalized_latitude is not None
            assert normalized_longitude is not None
            nearby_peaks = find_nearby_peaks(
                normalized_latitude,
                normalized_longitude,
            )
            is_local_prototype_region = (
                41.5 <= normalized_latitude <= 46.5
                and 18.0 <= normalized_longitude <= 23.5
            )
            confidence = 0.95 if is_local_prototype_region else 0.55

        return {
            "name": normalized_name,
            "latitude": normalized_latitude,
            "longitude": normalized_longitude,
            "user_note": normalized_note,
            "coordinates_valid": coordinates_valid,
            "nearby_peaks": nearby_peaks,
            "nearest_peak_distance_km": (
                float(nearby_peaks[0]["distance_km"]) if nearby_peaks else None
            ),
            "duplicate_risk": (
                classify_duplicate_risk(nearby_peaks)
                if coordinates_valid
                else "unknown"
            ),
            "validation_confidence": confidence,
        }
