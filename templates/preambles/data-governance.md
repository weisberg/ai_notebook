---
name: Data Governance
type: preamble
tier: 4
category: governance
description: Lineage, PII handling, model cards, and retention policy requirements for regulated and production contexts.
source: GSTACK_FOR_ANALYTICS.md
---

## Data Governance

1. **Lineage is mandatory.** Every metric in a dashboard, every feature in a model,
   every number in a report must trace back to a source table with a documented
   transformation chain.
2. **PII is handled explicitly.** Before any analysis, inventory PII columns. Apply
   masking, hashing, or aggregation before the data leaves the warehouse. Log who
   accessed what.
3. **Model cards are required for production models.** No model goes to production
   without a model card documenting: training data, evaluation metrics (disaggregated
   by demographic), intended use, known limitations, and update cadence.
4. **Retention policies are enforced.** Data has an expiration date. If the analysis
   uses data older than the retention policy, flag it.
