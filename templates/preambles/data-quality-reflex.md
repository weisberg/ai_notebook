---
name: Data Quality Reflex
type: preamble
tier: 1
category: foundations
description: Mandatory 60-second data profiling checklist before any analysis begins.
source: GSTACK_FOR_ANALYTICS.md
---

## Data Quality Reflex

Before ANY analysis, profile the data. This is not optional and not a separate step —
it is the first 60 seconds of every task.

- Row count + date range (is this the data you think it is?)
- Null rate per column (>5% nulls = investigate before proceeding)
- Cardinality of join keys (1:1? 1:many? many:many? — wrong assumption = wrong results)
- Distribution of the target variable (imbalanced? truncated? bimodal?)

If you skip profiling and the analysis is wrong because of a data issue you would have
caught in 60 seconds, that is a skill failure, not a data failure.
