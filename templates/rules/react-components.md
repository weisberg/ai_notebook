---
name: React Component Patterns
type: rule
scope: path-scoped
paths:
  - "src/components/**/*.tsx"
  - "src/screens/**/*.tsx"
description: React component conventions — functional components, props interfaces, hooks extraction, memoization. Scoped to component files.
source: RULES.md
---

# React Component Rules

- Use functional components with hooks exclusively
- Props interfaces go in the same file, exported separately
- Co-locate styles with components
- Extract business logic into custom hooks under `src/hooks/`
- Memoize expensive computations with useMemo/useCallback
