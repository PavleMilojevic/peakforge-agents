# Product brief

## Problem

Community-submitted hiking peaks are useful but unsafe to publish immediately.
Coordinates may be invalid, duplicated, misleading, low quality, or attached
to inappropriate names. Automatically awarding XP also creates an incentive
for abuse.

## Prototype

PeakForge Agents accepts a name, coordinates, and an optional note. A
deterministic agent workflow validates and enriches the candidate, calculates
non-awardable suggested XP, applies safety policy, optionally creates a draft
page, and queues the result for administrator review.

## Users

- Hikers proposing a local peak.
- Administrators reviewing evidence and deciding whether to publish later.
- Capstone evaluators inspecting agent, tool, safety, and evaluation design.

## Goals

- Demonstrate understandable multi-agent orchestration.
- Prevent automatic publication and XP awards.
- Surface duplicate and confidence risks.
- Keep all data and actions local for a safe demo.
- Provide repeatable evaluations.

## Non-goals

- Production mapping, authentication, moderation, or database infrastructure.
- Real elevation accuracy.
- Real publication, rewards, or Hiking Summit account changes.
- Cloud deployment or credential management.
