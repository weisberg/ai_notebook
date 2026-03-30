---
name: Database Migration Safety
type: rule
scope: path-scoped
paths:
  - "prisma/migrations/**/*"
  - "db/migrations/**/*"
description: Migration safety rules — rollback instructions, nullable-first pattern, lock time estimates. Scoped to migration files.
source: RULES.md
---

# Migration Safety Rules

- Always include rollback instructions in a comment block
- Test migrations on a copy of production data first
- Never delete columns in the same migration that removes code using them
- Add columns as nullable first, populate, then add constraints
- Include estimated lock time for large tables
