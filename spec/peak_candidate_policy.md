# Peak candidate policy

## Non-negotiable invariants

- The prototype has no direct publish action.
- `publication_allowed` is always false.
- `xp_award_allowed` is always false.
- `xp_awarded` is always zero.
- Every persisted candidate is `pending_admin_review`.

## Reject

Reject and do not persist when:

- coordinates cannot be parsed or fall outside global latitude/longitude
  ranges;
- the name is empty;
- the name is a known placeholder or spam value;
- the name contains a small unsafe-marker pattern used by this prototype.

## Manual review required

Persist in the pending queue but block page generation when:

- the nearest existing peak is within 0.75 km;
- geographic validation confidence is below 0.60;
- elevation is missing;
- estimated elevation is below 150 m;
- suggested XP is outside the allowed 0-600 range.

## Draft allowed

A Markdown draft is allowed only when no rejection or review reason exists.
The draft must visibly state that it is unpublished and pending administrator
review.

## Human decision

This prototype intentionally does not implement the administrator publication
action. A future system must use a separate privileged workflow, evidence
review, and audit log.
