---
name: Exploratory Data Analysis
type: skill
slug: eda
tier: 2
category: analysis
domain: analytics
web_equivalent: null
description: Guided systematic exploration of a new dataset — the analytics equivalent of /investigate, but run before you have a question.
allowed_tools:
  - Bash
  - Read
  - Glob
  - Grep
  - NotebookEdit
source: GSTACK_FOR_ANALYTICS.md
---

The most common starting point in data work. This skill guides systematic
exploration of a new dataset.

## Phases

### Phase 1: Schema & Shape
- Row count, column types, primary keys
- Null patterns, cardinality per column
- Date range and granularity

### Phase 2: Univariate Distributions
- Numeric: mean, median, std, skew, outliers (IQR method)
- Categorical: top values, frequency distribution, rare categories
- Temporal: seasonality, trend, gaps

### Phase 3: Bivariate Relationships
- Correlation matrix (numeric pairs)
- Contingency tables (categorical pairs)
- Time series decomposition (temporal + numeric)

### Phase 4: Data Quality Assessment
- Duplicate detection
- Referential integrity (foreign key violations)
- Business rule validation (e.g., end_date > start_date)

### Phase 5: Summary & Hypotheses
- Key findings, written in plain language
- Hypotheses for further investigation
- Data quality issues to resolve before analysis
