---
name: Privacy Audit
type: skill
slug: privacy-audit
tier: 4
category: security
domain: analytics
web_equivalent: cso
description: PII detection, GDPR/CCPA compliance, differential privacy assessment, data retention policy enforcement, and re-identification risk analysis.
allowed_tools:
  - Bash
  - Read
  - Glob
  - Grep
source: GSTACK_FOR_ANALYTICS.md
---

Replaces `/cso` for analytics workflows. Checks for data governance risks
instead of OWASP Top 10 and STRIDE threats.

## Audit checklist

### 1. PII Inventory
Catalog all columns containing personally identifiable information. Flag any PII
that's unmasked in non-production environments.

### 2. Access Control Review
Who can query what? Are role-based access controls enforced at the warehouse level?
Are there service accounts with overly broad permissions?

### 3. Data Retention Compliance
Is data older than the retention policy still queryable? Are deletion/anonymization
pipelines running on schedule?

### 4. Cross-Border Data Flows
Does data move between regulatory jurisdictions? (EU data processed in US = GDPR implications.)

### 5. Re-identification Risk
Can "anonymized" datasets be re-identified by combining fields?
(Zipcode + birthdate + gender identifies 87% of Americans.)

### 6. Model Fairness Audit
Does the model perform differently across demographic groups? Are protected
attributes (or proxies for them) used as features?

### 7. Logging & Auditability
Are data access events logged? Can you reconstruct who queried what data and when?
