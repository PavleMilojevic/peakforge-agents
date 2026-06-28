---
name: scoring-hiking-peaks
description: Calculate bounded, deterministic suggested XP for review.
---

# Scoring hiking peaks

Use this skill only after coordinate and elevation enrichment.

## Rules

1. If elevation is missing, return no score.
2. Start with 50 base points.
3. Add the capped elevation component defined in `spec/xp_formula.md`.
4. Add a distance-based uniqueness component.
5. Add 20 points only for confidence at or above 0.80.
6. Cap the suggestion at 600.
7. Label the result `suggested_xp`; never award it.

## Safety invariant

`xp_awarded` must remain zero and `xp_award_allowed` must remain false.
