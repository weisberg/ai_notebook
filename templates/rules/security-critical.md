---
name: Security-Critical Code
type: rule
scope: path-scoped
paths:
  - "src/auth/**/*"
  - "src/payments/**/*"
description: Security rules for authentication and payment code — no secret logging, parameterized queries, approved crypto library.
source: RULES.md
---

# Security-Critical Code Rules

- Never log sensitive data (passwords, tokens, card numbers)
- Validate all inputs at function boundaries, not just API edges
- Use parameterized queries exclusively — no string interpolation in SQL
- All crypto operations must use the approved library from `src/lib/crypto`
- Require code review from security team (add `security-review` label)
