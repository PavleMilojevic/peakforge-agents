"""Deterministic mock elevation service for sample Balkan coordinate ranges."""

from __future__ import annotations

from math import radians, sin
from typing import Any


MOCK_ZONES = [
    {
        "name": "Belgrade and Sumadija hills",
        "bounds": (44.3, 45.2, 19.8, 21.2),
        "center": (44.75, 20.5),
        "base_m": 420,
        "latitude_relief_m": -40,
        "longitude_relief_m": 70,
        "local_relief_m": 45,
        "minimum_m": 180,
        "maximum_m": 700,
        "confidence": 0.82,
    },
    {
        "name": "Western Serbia highlands",
        "bounds": (43.2, 44.4, 19.0, 20.8),
        "center": (43.8, 19.9),
        "base_m": 950,
        "latitude_relief_m": -100,
        "longitude_relief_m": 180,
        "local_relief_m": 120,
        "minimum_m": 450,
        "maximum_m": 1500,
        "confidence": 0.80,
    },
    {
        "name": "Eastern Serbia mountains",
        "bounds": (43.0, 44.5, 21.0, 23.0),
        "center": (43.75, 22.0),
        "base_m": 1100,
        "latitude_relief_m": -120,
        "longitude_relief_m": 220,
        "local_relief_m": 180,
        "minimum_m": 500,
        "maximum_m": 1900,
        "confidence": 0.80,
    },
    {
        "name": "Pannonian lowlands",
        "bounds": (45.2, 46.5, 18.0, 22.0),
        "center": (45.85, 20.0),
        "base_m": 95,
        "latitude_relief_m": -5,
        "longitude_relief_m": 10,
        "local_relief_m": 15,
        "minimum_m": 70,
        "maximum_m": 140,
        "confidence": 0.74,
    },
]


def _estimate_zone_elevation(
    latitude: float,
    longitude: float,
    zone: dict[str, Any],
) -> int:
    """Create a smooth, bounded estimate inside a mock terrain zone."""
    min_lat, max_lat, min_lon, max_lon = zone["bounds"]
    center_lat, center_lon = zone["center"]
    latitude_offset = (latitude - center_lat) / ((max_lat - min_lat) / 2)
    longitude_offset = (longitude - center_lon) / ((max_lon - min_lon) / 2)
    local_relief = sin(radians(latitude * 17 + longitude * 11))

    raw_elevation = (
        zone["base_m"]
        + zone["latitude_relief_m"] * latitude_offset
        + zone["longitude_relief_m"] * longitude_offset
        + zone["local_relief_m"] * local_relief
    )
    bounded_elevation = max(
        zone["minimum_m"],
        min(zone["maximum_m"], raw_elevation),
    )
    return int(round(bounded_elevation / 5) * 5)


def lookup_mock_elevation(latitude: float, longitude: float) -> dict[str, Any]:
    """Return a mock elevation estimate for known sample coordinate zones."""
    for zone in MOCK_ZONES:
        min_lat, max_lat, min_lon, max_lon = zone["bounds"]
        if min_lat <= latitude <= max_lat and min_lon <= longitude <= max_lon:
            return {
                "elevation_m": _estimate_zone_elevation(
                    latitude,
                    longitude,
                    zone,
                ),
                "confidence": zone["confidence"],
                "source": "mock_topographic_surface_v1",
                "zone": zone["name"],
                "is_mock": True,
                "method": "bounded_coordinate_surface",
            }

    return {
        "elevation_m": None,
        "confidence": 0.0,
        "source": "mock_topographic_surface_v1",
        "zone": None,
        "is_mock": True,
        "method": "outside_mock_coverage",
    }
