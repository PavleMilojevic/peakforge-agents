"""Markdown draft generation for policy-approved pending candidates."""

from __future__ import annotations

from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_GENERATED_PAGES_DIR = PROJECT_ROOT / "generated_pages"


def generate_peak_page(candidate: dict[str, Any]) -> str:
    """Create a draft page from validated candidate metadata."""
    note = candidate.get("user_note") or "No user note was supplied."
    elevation = candidate.get("elevation_m")
    elevation_text = (
        f"{elevation} m (mock estimate)" if elevation is not None else "Unknown"
    )
    nearby = candidate.get("nearby_peaks") or []
    nearby_text = (
        "\n".join(
            f"- {peak['name']}: {peak['distance_km']:.2f} km away, "
            f"{peak.get('elevation_m', 'unknown')} m"
            for peak in nearby[:3]
        )
        if nearby
        else "No existing peaks found within the lookup radius."
    )

    return f"""# {candidate['name']} - draft peak page

> **DRAFT ONLY - NOT PUBLISHED**
>
> Pending administrator review. No XP has been awarded.

## Peak details

- Coordinates: {candidate['latitude']:.5f}, {candidate['longitude']:.5f}
- Elevation: {elevation_text}
- Terrain zone: {candidate.get('terrain_zone') or 'Unknown'}
- Suggested XP: {candidate.get('suggested_xp')} (not awarded)
- Elevation source: {candidate.get('elevation_source')} (local mock)
- Validation confidence: {candidate.get('validation_confidence', 0):.2f}
- Duplicate risk: {str(candidate.get('duplicate_risk', 'unknown')).title()}

## Nearby known peaks

{nearby_text}

## Submitter note

{note}

## Review notice

An administrator must verify the location, identity, access conditions, and safety
information before this candidate can be considered for publication.
"""


def save_peak_page(
    markdown: str,
    candidate_id: str,
    output_dir: Path = DEFAULT_GENERATED_PAGES_DIR,
) -> Path:
    """Save a generated draft page and return its path."""
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"{candidate_id}.md"
    output_path.write_text(markdown, encoding="utf-8")
    return output_path
