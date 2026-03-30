---
name: Drift Monitor
type: skill
slug: drift-monitor
tier: 3
category: monitoring
domain: analytics
web_equivalent: canary
description: Post-deploy monitoring for ML models or dashboards. Detects feature drift, prediction drift, and data quality degradation.
allowed_tools:
  - Bash
  - Read
  - Glob
  - Grep
source: GSTACK_FOR_ANALYTICS.md
---

Replaces `/canary` for analytics workflows.

## What changes from /canary

- Detects **feature drift** (input distribution changes)
- Detects **prediction drift** (output distribution changes)
- Detects **data quality degradation** (null spikes, schema changes, freshness lag)
- Monitors dashboards for stale data or broken queries
- Uses statistical tests (KL divergence, PSI, KS test) rather than simple thresholds
