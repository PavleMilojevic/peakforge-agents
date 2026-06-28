"""Candidate metadata enrichment agent."""

from __future__ import annotations

from typing import Any

from tools.elevation import lookup_mock_elevation
from tools.xp_calculator import calculate_suggested_xp


class EnrichmentAgent:
    """Add mock elevation, region metadata, and deterministic suggested XP."""

    def run(self, candidate: dict[str, Any]) -> dict[str, Any]:
        if not candidate.get("coordinates_valid"):
            return {
                "elevation_m": None,
                "elevation_confidence": 0.0,
                "elevation_source": None,
                "terrain_zone": None,
                "elevation_is_mock": True,
                "elevation_method": "coordinates_invalid",
                "suggested_xp": None,
                "xp_awarded": 0,
            }

        elevation = lookup_mock_elevation(
            float(candidate["latitude"]),
            float(candidate["longitude"]),
        )
        nearby_peaks = candidate.get("nearby_peaks") or []
        nearest_distance = (
            float(nearby_peaks[0]["distance_km"]) if nearby_peaks else None
        )
        combined_confidence = min(
            float(candidate.get("validation_confidence") or 0.0),
            float(elevation["confidence"]),
        )
        suggested_xp = calculate_suggested_xp(
            elevation["elevation_m"],
            nearest_distance,
            combined_confidence,
        )
        return {
            "elevation_m": elevation["elevation_m"],
            "elevation_confidence": elevation["confidence"],
            "elevation_source": elevation["source"],
            "terrain_zone": elevation["zone"],
            "elevation_is_mock": elevation["is_mock"],
            "elevation_method": elevation["method"],
            "suggested_xp": suggested_xp,
            "xp_awarded": 0,
        }
