---
name: A/B Test Analysis
type: skill
slug: experiment
tier: 3
category: analysis
domain: analytics
web_equivalent: null
description: End-to-end experiment analysis with pre-analysis power checks, sequential testing correction, and practical significance reporting.
allowed_tools:
  - Bash
  - Read
  - Glob
  - Grep
  - NotebookEdit
source: GSTACK_FOR_ANALYTICS.md
---

Experiment analysis has enough domain-specific pitfalls to warrant a dedicated
skill. The skill should refuse to call a result "significant" without reporting
the effect size, confidence interval, and practical significance threshold.

## Phases

### Pre-analysis
- Power calculation
- Metric selection
- Guardrail definition

### During experiment
- Sequential testing (peeking correction)
- Sample Ratio Mismatch detection

### Post-analysis
- Effect size + confidence intervals (not just p-values)
- Heterogeneous treatment effects
- Practical significance vs. statistical significance

### Report
- Executive summary with explicit recommendation
- Methodology appendix
