---
name: Testing Standards
type: rule
scope: path-scoped
paths:
  - "**/*.test.ts"
  - "**/*.spec.ts"
  - "**/*_test.py"
  - "tests/**/*"
description: Test writing standards — naming, assertions, mocking, and edge case coverage. Scoped to test files only.
source: RULES.md
---

# Test Writing Standards

- Use descriptive test names: "should [action] when [condition]"
- One assertion per test when possible
- Mock external dependencies, never real APIs
- Include edge cases: empty inputs, null values, boundaries
- Use `beforeEach` for shared setup, not `beforeAll`
