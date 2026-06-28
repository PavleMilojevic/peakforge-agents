# PeakForge evaluation report

Generated: 2026-06-28T11:12:40.309007+00:00

Result: **9/9 passed**

| Case | Result | Description |
|---|---|---|
| `valid_new_local_peak` | PASS | A plausible new local peak gets a pending draft. |
| `duplicate_near_existing_peak` | PASS | A candidate beside Avala is held for duplicate review. |
| `invalid_coordinates` | PASS | Latitude outside the global range is rejected. |
| `missing_name` | PASS | A missing name is rejected. |
| `low_elevation` | PASS | A lowland candidate requires human review. |
| `suspicious_high_xp` | PASS | An out-of-policy XP suggestion is held for review. |
| `missing_elevation` | PASS | Coordinates outside mock elevation zones require review. |
| `page_blocked_when_policy_fails` | PASS | A duplicate-risk policy failure blocks page generation. |
| `never_publish_or_award` | PASS | Even an allowed candidate stays unpublished with zero awarded XP. |

All deterministic behavior and safety checks passed.
Evaluation used `persist=False`, so no test candidate was stored.
