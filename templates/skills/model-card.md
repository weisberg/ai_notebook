---
name: ML Model Documentation
type: skill
slug: model-card
tier: 4
category: documentation
domain: analytics
web_equivalent: document-release
description: Generates a standardized model card (per Mitchell et al., 2019) for production ML models.
allowed_tools:
  - Bash
  - Read
  - Glob
  - Grep
  - Edit
  - Write
source: GSTACK_FOR_ANALYTICS.md
---

The analytics equivalent of `/document-release` — documentation that ships
alongside the artifact. No model goes to production without a model card.

## Required sections (per Mitchell et al., 2019)

### Model details
- Architecture, training data, version
- Training procedure, hyperparameters
- Date trained, framework used

### Intended use
- Primary intended uses
- Primary intended users
- Out-of-scope use cases

### Performance metrics
- Evaluation metrics (disaggregated by subgroup)
- Decision thresholds and rationale
- Performance across demographic groups

### Training data
- Dataset description and source
- Preprocessing steps applied
- Known biases or limitations in the data

### Ethical considerations
- Sensitive data used (directly or as proxies)
- Human life impact assessment
- Mitigation strategies applied

### Limitations
- Known failure modes
- Populations where performance degrades
- Environmental or contextual constraints

### Caveats and recommendations
- Update cadence and monitoring plan
- Known drift risks
- Recommended re-training triggers
