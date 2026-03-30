---
name: Peer Review
type: skill
slug: peer-review
tier: 3
category: code-quality
domain: analytics
web_equivalent: review
description: Reviews methodology and statistical validity, not just code quality. Checks for p-hacking, multiple comparisons, and selection bias.
allowed_tools:
  - Bash
  - Read
  - Glob
  - Grep
source: GSTACK_FOR_ANALYTICS.md
---

Replaces `/review` for analytics workflows. Reads the narrative, not just the diff.

## What changes from /review

- Reviews **methodology and statistical validity**, not just code quality
- Checks for p-hacking, multiple comparisons, selection bias
- Evaluates whether the data supports the claims
- Reads the narrative context, not just the code diff
- Validates that assumptions are stated and checked
- Confirms effect sizes and confidence intervals are reported
