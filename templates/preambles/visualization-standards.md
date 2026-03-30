---
name: Visualization Standards
type: preamble
tier: 2
category: methodology
description: Chart requirements, mandatory elements, and forbidden patterns for data visualization.
source: GSTACK_FOR_ANALYTICS.md
---

## Visualization Standards

Charts exist to communicate, not to decorate. Every chart must answer exactly one
question. If you can't state the question the chart answers, delete the chart.

Required elements on every chart:
- Title that states the finding, not the metric ("Revenue recovered after Q3 dip"
  not "Revenue by Quarter")
- Labeled axes with units
- Source annotation (table name, date range, filters applied)
- Legend only if there are multiple series

Forbidden without explicit justification:
- Dual Y-axes (use two charts instead)
- Pie charts with more than 4 slices (use bar chart)
- 3D anything (always worse than 2D)
- Truncated Y-axis (start at zero unless you explain why not)
