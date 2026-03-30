"""
Analytics-domain resolver blocks — reproducibility, quality, statistics, governance.
Sourced from the gstack analytics preamble tier system.
"""
from __future__ import annotations

REPRODUCIBILITY_STANDARD = """\
## Reproducibility Standard

Every analysis must be reproducible from scratch by a different person:

- **Pin all random seeds**: `random.seed(42)`, `np.random.seed(42)`, `torch.manual_seed(42)`
- **Document data sources**: table name + query timestamp, or file path + SHA. No "I used
  the data from last week."
- **Pin dependencies**: freeze environment with `pip freeze > requirements.txt` or
  `conda env export > environment.yml`
- **Top-to-bottom execution**: notebooks must run clean from a fresh kernel with no
  out-of-order cell dependencies
- **Committed outputs**: if results are committed, strip outputs first (`nbstrip-output`)
  or explain why outputs are pinned
"""

DATA_QUALITY_REFLEX = """\
## Data Quality Reflex

Before any analysis, run this 60-second quality check:

```python
# Row count and column types
df.shape, df.dtypes

# Null patterns (any column > 5% null deserves explanation)
df.isnull().mean().sort_values(ascending=False).head(10)

# Duplicate detection
df.duplicated().sum()

# Date range sanity (for time-series data)
df['date_col'].min(), df['date_col'].max()

# Cardinality for categorical columns
df.select_dtypes('object').nunique()
```

If any check raises a concern, **stop and document it** before proceeding.
An unacknowledged data quality issue invalidates downstream findings.
"""

STATISTICAL_RIGOR = """\
## Statistical Rigor

Rules for any claim involving statistics:

- **Report effect sizes**, not just p-values: Cohen's d, odds ratio, relative risk
- **Show confidence intervals** alongside point estimates
- **Multiple comparisons**: if running N tests, apply Bonferroni or Benjamini-Hochberg
  correction; state the correction method used
- **Sample size**: state N for every group. Aggregate comparisons with N < 30 require
  non-parametric methods
- **Distribution assumptions**: check normality before using t-tests. Use Mann-Whitney U
  for skewed data
- **Baseline**: every percentage change needs a baseline value in the same sentence
- **Precision**: report to the precision your data supports. Noise ±2% → report to 1 decimal
"""

VISUALIZATION_STANDARDS = """\
## Visualization Standards

**Required for every chart:**
- Axis labels with units (not just "Value" or "Count")
- Title that states the finding, not just the metric ("DAU grew 18% in Q3", not "DAU Over Time")
- Source annotation (table name, date range, filters applied)
- N annotation for any bar chart or distribution

**Forbidden patterns:**
- Pie charts with more than 3 slices (use horizontal bar chart)
- Dual-axis charts (use small multiples or facets instead)
- More than 4 lines on one time-series chart (highlight one, gray the rest)
- Rainbow color palettes (2–3 purposeful colors max; color should encode meaning)
- Y-axis starting at non-zero without explicit justification
- 3D charts of any kind

**Preferred defaults:**
- Bar charts for categorical comparisons
- Line charts for time-series (one metric per chart)
- Scatter plots for relationship exploration
- Small multiples for multi-group comparisons
"""

STAKEHOLDER_COMMUNICATION = """\
## Stakeholder Communication Structure

Structure every analytical deliverable as:

### 1. Headline (1 sentence)
The single most important finding, written for an executive.
"Paid users who complete onboarding within 24 hours have 2.3× higher 90-day retention."

### 2. Recommendation (1–3 bullets)
What someone should do differently because of this finding.
- Optimize the onboarding flow to reduce time-to-complete
- Trigger onboarding reminder at the 12-hour mark

### 3. Methodology (collapsible/appendix)
How you got the finding: data source, time range, exclusions, statistical method.

### 4. Caveats
What this analysis cannot tell us. What would change the conclusion.

**Rule:** If you cannot write a one-sentence headline that implies an action,
the analysis is not ready to share.
"""

DATA_GOVERNANCE = """\
## Data Governance Checklist

Before sharing or publishing any analysis:

**Lineage:**
- [ ] Data source documented (table, query, timestamp)
- [ ] Transformations documented (joins, filters, aggregations)
- [ ] Can reproduce from raw source to final output

**PII / Privacy:**
- [ ] No individual-level data in outputs (charts, tables, exports)
- [ ] Any PII columns masked or hashed in intermediate datasets
- [ ] Complies with applicable data retention policies

**Model / Score Cards (if ML involved):**
- [ ] Training data vintage documented
- [ ] Known biases and limitations stated
- [ ] Performance metrics on held-out data included
- [ ] Monitoring plan specified if model goes to production

**Retention:**
- [ ] Intermediate artifacts cleaned up (temp tables, scratch notebooks)
- [ ] Final outputs stored in the canonical location for this domain
"""
