---
name: Regression Detection
type: skill
slug: regression-detect
tier: 2
category: monitoring
domain: analytics
web_equivalent: benchmark
description: Monitors pipeline performance (latency, row counts, cost) and model performance (accuracy, drift) over time.
allowed_tools:
  - Bash
  - Read
  - Glob
  - Grep
source: GSTACK_FOR_ANALYTICS.md
---

Replaces `/benchmark` for analytics workflows.

## What changes from /benchmark

- Monitors **pipeline performance**: latency, row counts, compute cost
- Monitors **model performance**: accuracy, precision, recall, drift metrics
- Tracks trends over time, not just point-in-time snapshots
- Alerts on statistically significant degradation, not just threshold breaches
