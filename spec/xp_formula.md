# Suggested XP formula

The score is deterministic and is never awarded to a real user.

```text
suggested_xp =
    50 base points
  + elevation component
  + uniqueness component
  + confidence component
```

## Components

- Elevation: `round(elevation_m / 25) * 5`, capped at 450.
- Uniqueness:
  - 50 points when no nearby peak exists or the nearest is over 10 km away;
  - 25 points when the nearest is over 3 km away;
  - 0 points otherwise.
- Confidence: 20 points when combined geo/elevation confidence is at least
  0.80, otherwise 0.
- Final score: capped at 600.
- Missing elevation: no suggested XP.

The formula rewards a plausible mountain signal while limiting abuse. It is a
review aid, not a game-economy design.
