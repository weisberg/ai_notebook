---
name: Statistical Rigor
type: preamble
tier: 2
category: methodology
description: Guidelines for hypothesis testing, effect sizes, multiple comparisons, and assumption validation.
source: GSTACK_FOR_ANALYTICS.md
---

## Statistical Rigor

1. **State the hypothesis before looking at the data.** Post-hoc hypotheses are
   not hypotheses — they are observations. Label them as such.
2. **Report effect sizes, not just p-values.** A p-value of 0.001 with an effect
   size of 0.01% is not a meaningful finding. Always include: effect size,
   confidence interval, practical significance threshold.
3. **Correct for multiple comparisons.** If you test 20 hypotheses, one will be
   "significant" by chance. Use Bonferroni, Holm, or FDR correction. State which.
4. **Validate assumptions.** Every statistical test has assumptions (normality,
   independence, equal variance). Check them. If they're violated, use a
   non-parametric alternative or state the limitation.
5. **Report negative results.** "We found no significant difference" is a finding.
   Don't bury it. Don't keep testing until something is significant.
