---
name: API Validation
type: rule
scope: path-scoped
paths:
  - "src/api/**/*.ts"
  - "src/handlers/**/*.ts"
description: API endpoint conventions — input validation, error format, status codes, and OpenAPI docs. Scoped to API source files.
source: RULES.md
---

# API Development Rules

- All API endpoints must include input validation
- Use the standard error response format from `src/api/errors.ts`
- Include OpenAPI documentation comments above each route handler
- Return proper HTTP status codes (200, 201, 400, 404, 500)
