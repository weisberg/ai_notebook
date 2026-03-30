---
name: SQL Review
type: skill
slug: validate-sql
tier: 2
category: code-quality
domain: analytics
web_equivalent: null
description: Reviews SQL for correctness, performance, readability, and warehouse-specific best practices.
allowed_tools:
  - Bash
  - Read
  - Glob
  - Grep
source: GSTACK_FOR_ANALYTICS.md
---

SQL is the lingua franca of analytics. This skill reviews SQL across four dimensions.

## Correctness
- JOIN fanout detection
- GROUP BY errors
- NULL handling (IS NULL vs = NULL, COALESCE placement)
- Window function frame specification

## Performance
- Missing indexes
- Full table scans
- Cartesian products
- Subquery vs CTE efficiency

## Readability
- CTEs vs subqueries (prefer CTEs for readability)
- Naming conventions (table aliases, column aliases)
- Comment quality and placement
- Consistent formatting

## Warehouse-specific checks

### Snowflake
- Clustering key alignment with query patterns
- Warehouse auto-suspend configuration
- COPY INTO best practices

### BigQuery
- Partition pruning effectiveness
- Slot utilization during peak hours
- Materialized view candidates

### Redshift
- Sort key selection
- Distribution style optimization
- VACUUM and ANALYZE cadence
