---
name: probe
type: tool
replaces: browse
domain: analytics
description: Data profiling and execution engine — the analytics equivalent of the browse CLI. Wraps Jupyter kernel protocol, data profiling, SQL execution, schema introspection, and visualization capture.
source: GSTACK_FOR_ANALYTICS.md
---

## Capabilities

| Capability | browse (web) | probe (analytics) |
|---|---|---|
| Execute in context | Load a URL in Chromium | Execute a notebook cell / SQL query |
| Snapshot state | Screenshot + DOM tree | Data profile + summary statistics |
| Navigate structure | Follow links, click buttons | Traverse tables, follow foreign keys |
| Extract content | CSS selectors on HTML | Column statistics, sample rows, schema |
| Validate output | Visual regression (pixel diff) | Statistical regression (distribution diff) |

## Command reference

```bash
probe profile data.csv                    # Column stats, missing values, distributions
probe profile --sql "SELECT * FROM users" # Same, but from a warehouse query
probe execute notebook.ipynb              # Run all cells, capture outputs
probe execute notebook.ipynb --cell 5     # Run through cell 5, return output
probe schema --warehouse snowflake        # List all accessible tables + freshness
probe lineage orders                      # Trace upstream dependencies of `orders` table
probe snapshot notebook.ipynb             # Full state: cell outputs + data profiles
probe diff snapshot-a.json snapshot-b.json  # Compare two notebook states
probe lint notebook.ipynb                 # Check for out-of-order execution, undefined vars
probe baseline save                       # Store historical profile for delta comparison
probe baseline compare                    # Compare current data against stored baseline
```

## Components
- **Jupyter kernel protocol** — execute cells, capture outputs, restart kernels
- **Data profiling** — column types, nulls, distributions, cardinality (lighter than ydata-profiling)
- **SQL execution** — run queries against configured warehouses, return result summaries
- **Schema introspection** — list tables, columns, relationships, freshness timestamps
- **Visualization capture** — render matplotlib/plotly figures to images for review
