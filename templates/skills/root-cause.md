---
name: Root Cause Analysis
type: skill
slug: root-cause
tier: 2
category: debugging
domain: analytics
web_equivalent: investigate
description: Systematic debugging for data anomalies — "why did revenue drop 15% on Tuesday?" Combines SQL exploration with hypothesis testing.
allowed_tools:
  - Bash
  - Read
  - Glob
  - Grep
source: GSTACK_FOR_ANALYTICS.md
---

Replaces `/investigate` for analytics workflows. Same systematic debugging,
applied to data anomalies instead of code bugs.

## What changes from /investigate

- Investigates **data anomalies**, not code bugs
- Combines SQL exploration with hypothesis testing
- Example question: "Why did revenue drop 15% on Tuesday?"
- Follows the same iron law: **no conclusions without root cause investigation first**
- Traces through data pipelines, not just code paths
