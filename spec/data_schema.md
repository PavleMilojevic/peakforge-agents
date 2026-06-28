# Data schema

## Existing peak

```json
{
  "peak_id": "existing-avala",
  "name": "Avala",
  "latitude": 44.6863,
  "longitude": 20.5143,
  "elevation_m": 511
}
```

## Submission input

```json
{
  "name": "Vidikovac Zora",
  "latitude": 44.9,
  "longitude": 20.9,
  "user_note": "Possible local summit."
}
```

## Pending candidate

Important fields:

- `candidate_id`: prototype-generated identifier.
- `submitted_at`: UTC ISO timestamp.
- `name`, `latitude`, `longitude`, `user_note`: normalized input.
- `coordinates_valid`: global range validation result.
- `nearby_peaks`: existing records with `distance_km`.
- `nearest_peak_distance_km`, `duplicate_risk`: nearest match and a
  distance-based `low`, `medium`, or `high` classification.
- `validation_confidence`: confidence in coordinate-region validation.
- `elevation_m`, `elevation_confidence`, `elevation_source`, `terrain_zone`:
  bounded local mock enrichment, explicitly marked as an estimate.
- `suggested_xp`: deterministic proposal; never an award.
- `xp_awarded`: always `0`.
- `policy`: decision, reason codes, and enforced invariants.
- `status`: always `pending_admin_review` for persisted candidates.
- `published`: always `false`.

Rejected candidates may be returned to the caller with `status: rejected`, but
they are not written to `pending_peaks.json`.

The orchestrator response also includes human-readable `workflow_steps`, the
allowed next step, pending storage path, and whether persistence succeeded.
