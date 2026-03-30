---
name: chart
type: tool
replaces: design
domain: analytics
description: Visualization critique and generation engine — the analytics equivalent of the design CLI. Encodes Tufte, Few, and Wilkinson principles.
source: GSTACK_FOR_ANALYTICS.md
---

## Command reference

```bash
chart critique figure.png                 # Tufte-informed critique of a chart
chart suggest --data profile.json         # Recommend chart types for this data shape
chart generate --spec vega-lite.json      # Render a Vega-Lite spec to image
chart compare fig-a.png fig-b.png         # Side-by-side critique of two approaches
chart dashboard --layout spec.yaml        # Generate dashboard wireframe
```

## Critique engine
Encodes data visualization principles (Tufte, Few, Wilkinson) and rejects the
analytics equivalents of "AI slop" — the same way the design binary encodes
UI principles.

## Principles enforced
- Every chart answers exactly one question
- Title states the finding, not the metric
- Axes are labeled with units
- Source annotation is present
- Color encodes meaning, not decoration
- No dual Y-axes, 3D charts, or pie charts with >4 slices without justification
