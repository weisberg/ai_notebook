---
name: Data Lineage Tracing
type: skill
slug: lineage
tier: 2
category: analysis
domain: analytics
web_equivalent: null
description: Traces the full dependency chain of a metric, column, or dashboard tile — the analytics equivalent of "where is this function called?"
allowed_tools:
  - Bash
  - Read
  - Glob
  - Grep
source: GSTACK_FOR_ANALYTICS.md
---

"Where does this number come from?" is the analytics equivalent of "where is this
function called?"

## Input
A metric, a column, or a dashboard tile.

## Output
The full dependency chain:

```
raw.stripe_charges (Snowflake, loaded by Fivetran, 6h lag)
  -> staging.stg_charges (dbt model, daily refresh)
    -> marts.revenue (dbt model, joins with stg_customers)
      -> dashboard.revenue_tile (Looker, cached 1h)
```

## Data sources to combine
- Warehouse metadata (table schemas, freshness timestamps)
- dbt manifest.json (model dependencies, transformation logic)
- BI tool API (dashboard tile → query mapping)
- Orchestrator DAG (scheduling, refresh cadence)
