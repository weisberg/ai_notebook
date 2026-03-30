---
name: Analytics Anti-Slop Blacklist
type: anti-slop
domain: analytics
description: 12 common AI-generated analysis anti-patterns to detect and reject — the analytics equivalent of the UI slop blacklist.
source: GSTACK_FOR_ANALYTICS.md
---

## The 12 Analytics Anti-Patterns

### 1. The correlation-causation leap
"Users who complete onboarding have 3x higher retention" does not mean "improve
onboarding to increase retention." That's selection bias until you run an experiment.

### 2. The pie chart reflex
AI defaults to pie charts for any categorical breakdown. Bar charts are almost always
better. Exception: exactly 2-3 parts of a whole where proportions matter more than values.

### 3. The rainbow dashboard
Every chart a different color, no consistent palette, no semantic meaning to color
choices. Use 2-3 colors max, with color encoding meaning (red = bad, green = good,
gray = context).

### 4. The vanity metric highlight
AI gravitates toward the biggest number, the most impressive-looking chart, regardless
of whether it answers the business question. "Total users" is not interesting; "active
users who completed a purchase" is.

### 5. The missing denominator
"500 support tickets last month!" Out of how many users? Is that up or down? What's
the baseline? Good analyses always show rates, not just absolute numbers.

### 6. The unqualified average
Reporting mean without median, standard deviation, or distribution shape. If the
distribution is skewed (and it almost always is), the mean is misleading. Always show
the distribution or report both mean and median.

### 7. The cherry-picked time range
Picking a start date that makes the trend look good. Always show enough history to
see the pattern. Ask whether the time range is representative.

### 8. The p-value parade
Running 20 statistical tests and reporting the 3 that were "significant." Without
multiple comparison correction, 1 in 20 will be significant by chance.

### 9. The false precision
"Churn rate: 4.2873%." If the data has +-2% noise, the extra decimals are false
confidence. Report to the precision your data supports.

### 10. The insight-free summary
"Revenue was $4.2M in Q1, up from $3.8M in Q4." That's a number with a direction,
not an insight. An insight explains why and what to do about it.

### 11. The spaghetti line chart
Eight time series on one chart with a squint-to-read legend. More than 3-4 lines:
facet into small multiples or highlight the one that matters and gray out the rest.

### 12. The "interesting" without "actionable"
Before including a finding, answer: "What would someone do differently because of
this?" If the answer is "nothing," cut it.
