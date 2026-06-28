"""Deterministic suggested-XP calculation."""

from __future__ import annotations


def calculate_suggested_xp(
    elevation_m: int | None,
    nearest_peak_distance_km: float | None,
    confidence: float,
) -> int | None:
    """Calculate non-awardable suggested XP from transparent local signals."""
    if elevation_m is None:
        return None

    base_points = 50
    elevation_points = min(450, round(elevation_m / 25) * 5)

    if nearest_peak_distance_km is None or nearest_peak_distance_km > 10:
        uniqueness_points = 50
    elif nearest_peak_distance_km > 3:
        uniqueness_points = 25
    else:
        uniqueness_points = 0

    confidence_points = 20 if confidence >= 0.8 else 0
    return min(600, base_points + elevation_points + uniqueness_points + confidence_points)
