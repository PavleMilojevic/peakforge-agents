---
name: validating-peak-candidates
description: Validate and de-duplicate an untrusted hiking peak submission.
---

# Validating peak candidates

Use this skill when a new peak name and coordinates enter the workflow.

## Steps

1. Normalize whitespace in the name and note.
2. Parse latitude and longitude as finite numbers.
3. Reject values outside latitude `-90..90` or longitude `-180..180`.
4. Assign lower confidence outside the prototype's local Balkan region.
5. Search existing peaks within five kilometers using haversine distance.
6. Mark the duplicate risk high when the nearest peak is within 0.75 km.
7. Return structured fields; never publish or modify an existing peak.

## Output contract

Return normalized input, `coordinates_valid`, `validation_confidence`, and
`nearby_peaks` ordered nearest first.
