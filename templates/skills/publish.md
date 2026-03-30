---
name: Publish
type: skill
slug: publish
tier: 3
category: shipping
domain: analytics
web_equivalent: ship
description: Deploys a notebook, dashboard, or pipeline. Validates reproducibility before publishing and generates a model card or analysis summary.
allowed_tools:
  - Bash
  - Read
  - Edit
  - Write
  - Glob
  - Grep
source: GSTACK_FOR_ANALYTICS.md
---

Replaces `/ship` for analytics workflows. The output is not a deployed binary —
it's a published analysis, dashboard, or pipeline.

## What changes from /ship

- Validates **reproducibility** before publishing (environment pinned, data sources
  documented, random seeds set, notebook runs top-to-bottom)
- Generates a **model card or analysis summary** instead of a CHANGELOG entry
- Refuses to publish an analysis that references live data without a snapshot
- Supports multiple publish targets: notebook repository, dashboard platform,
  pipeline orchestrator, stakeholder email

## Dual-output mode

1. **Technical output:** Full methodology, code, statistical details (for peer review)
2. **Executive output:** Headline finding, key chart, recommendation, one page max

Route each appropriately — technical version to the team's repo, executive
version to the stakeholder's inbox or dashboard.
