---
name: Data Quality
type: skill
slug: data-quality
tier: 2
category: debugging
domain: analytics
web_equivalent: qa-only
description: Profiles data for completeness, consistency, and freshness. Detects schema drift, null spikes, and distribution shifts. Reports but does not fix.
allowed_tools:
  - Bash
  - Read
  - Glob
  - Grep
source: GSTACK_FOR_ANALYTICS.md
---

Replaces `/qa-only` for analytics workflows. Reports but doesn't fix.

## What changes from /qa-only

- Profiles data for **completeness, consistency, freshness**
- Detects schema drift, null spikes, distribution shifts
- Reports **confidence, severity, and trend** — not just pass/fail
- A null rate of 3% isn't a problem. A null rate that was 0.1% yesterday and is
  3% today is a critical alert. Same number, completely different interpretation.
- Quality checks need baselines and history to compute deltas
