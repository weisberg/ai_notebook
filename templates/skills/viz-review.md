---
name: Visualization Review
type: skill
slug: viz-review
tier: 2
category: code-quality
domain: analytics
web_equivalent: design-review
description: Critiques charts and dashboards using data visualization principles. Checks for misleading scales, inappropriate chart types, and accessibility.
allowed_tools:
  - Bash
  - Read
  - Glob
  - Grep
source: GSTACK_FOR_ANALYTICS.md
---

Replaces `/design-review` for analytics workflows. Applies Tufte, Few, and
Wilkinson principles instead of UI design principles.

## What changes from /design-review

- Critiques **charts and dashboards**, not UI mockups
- Checks for misleading scales, inappropriate chart types, accessibility issues
- Enforces the visualization standards preamble
- Rejects the analytics equivalents of "AI slop" (see anti-slop-analytics template)
