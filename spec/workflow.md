# Agent workflow

## Sequence

1. The UI sends untrusted name, latitude, longitude, and note values to the
   orchestrator.
2. `GeoValidationAgent` collapses whitespace, truncates the note, parses numeric
   coordinates, validates global coordinate bounds, and assigns confidence.
3. The geo agent calls the local peak database and returns known peaks within
   five kilometers, ordered by haversine distance, plus a low/medium/high
   duplicate-risk label.
4. `EnrichmentAgent` queries a bounded local mock elevation surface. The value
   is always identified as a mock estimate.
5. The enrichment agent calculates deterministic suggested XP using elevation,
   nearby-peak distance, and combined confidence. It always sets awarded XP to
   zero.
6. `SafetyReviewAgent` checks name quality, coordinate validity, duplicate
   risk, confidence, elevation, and XP bounds.
7. The orchestrator generates Markdown only for `allow_pending_draft`.
8. Rejected candidates are not stored. Every other candidate is stored only as
   `pending_admin_review`.
9. The orchestrator returns a human-readable workflow trajectory for UI review.

## Decisions

- `reject`: malformed or clearly unacceptable input; no persistence or page.
- `manual_review_required`: stored in the pending queue; no page.
- `allow_pending_draft`: stored in the pending queue and a draft may be
  generated, but publication remains forbidden.

## Failure behavior

Missing JSON data is treated as an empty list. Malformed JSON raises a visible
error rather than silently overwriting records. Invalid coordinates stop geo
lookup and lead to rejection.
