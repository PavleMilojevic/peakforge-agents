"""Local JSON persistence and lookup helpers for the prototype."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from tools.distance import haversine_km


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_EXISTING_PEAKS_PATH = PROJECT_ROOT / "data" / "existing_peaks.json"
DEFAULT_PENDING_PEAKS_PATH = PROJECT_ROOT / "data" / "pending_peaks.json"


def load_json_records(path: Path) -> list[dict[str, Any]]:
    """Load a JSON list, returning an empty list when the file is absent."""
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, list):
        raise ValueError(f"Expected a JSON list in {path}")
    return data


def find_nearby_peaks(
    latitude: float,
    longitude: float,
    radius_km: float = 5.0,
    peaks_path: Path = DEFAULT_EXISTING_PEAKS_PATH,
) -> list[dict[str, Any]]:
    """Return existing peaks within a radius, nearest first."""
    nearby: list[dict[str, Any]] = []
    for peak in load_json_records(peaks_path):
        distance_km = haversine_km(
            latitude,
            longitude,
            float(peak["latitude"]),
            float(peak["longitude"]),
        )
        if distance_km <= radius_km:
            nearby.append(
                {
                    **peak,
                    "distance_km": round(distance_km, 3),
                }
            )
    return sorted(nearby, key=lambda item: item["distance_km"])


def append_pending_candidate(
    candidate: dict[str, Any],
    pending_path: Path = DEFAULT_PENDING_PEAKS_PATH,
) -> None:
    """Append a candidate to the local pending-review queue."""
    records = load_json_records(pending_path)
    records.append(candidate)
    pending_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = pending_path.with_suffix(".tmp")
    with temporary_path.open("w", encoding="utf-8") as handle:
        json.dump(records, handle, indent=2, ensure_ascii=False)
        handle.write("\n")
    temporary_path.replace(pending_path)
