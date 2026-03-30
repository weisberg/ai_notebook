---
name: Rules System Architecture
type: reference
domain: general
description: How .claude/rules/ works — modular path-scoped project instructions as an alternative to monolithic CLAUDE.md files. Loading behavior, glob syntax, priority hierarchy, and best practices.
source: RULES.md
---

## Overview

`.claude/rules/` is a modular alternative to monolithic CLAUDE.md. Each `.md` file
covers a single concern and can optionally be scoped to specific file paths using
glob patterns. Rules load with the **same high priority as CLAUDE.md**.

## Loading behavior

**Unconditional rules** (no `paths` frontmatter): load at session start, always in context.

**Path-scoped rules** (`paths` frontmatter): load only when Claude reads files matching
the glob pattern. They remain available for the duration of that interaction.

Key caveat: path-scoped rules trigger on **file read**, not file creation.

## Memory hierarchy (precedence order)

```
Enterprise / Managed Policy CLAUDE.md  (highest)
~/.claude/CLAUDE.md (global user)
~/.claude/rules/*.md (user-level rules)
Project CLAUDE.md
Project .claude/rules/*.md
Subdirectory CLAUDE.md files
User's message                         (lowest, but most specific)
```

## Frontmatter format

```yaml
---
paths:
  - "src/api/**/*.ts"
  - "src/handlers/**/*.ts"
---
```

The key is `paths` (not `globs`). Accepts a standard YAML list of glob strings.

## Common glob patterns

| Pattern | Matches |
|---------|---------|
| `**/*.py` | All Python files anywhere |
| `src/api/**/*.ts` | TypeScript under src/api/ |
| `**/*.test.{ts,tsx}` | All TypeScript test files |
| `prisma/migrations/**/*` | Everything under Prisma migrations |
| `*.md` | Markdown in project root only |
| `src/components/**/*.tsx` | React components |
| `**/*.{css,scss,less}` | All stylesheets |

## Instruction budget

- ~100-150 effective instruction slots after Claude Code's system prompt (~50 slots)
- Unconditional rules all compete for the same budget
- Path scoping is what actually reduces noise
- One concern per file; ~30 instructions max per file

## Rules vs CLAUDE.md vs Skills

| | CLAUDE.md | Rules | Skills |
|---|---|---|---|
| Loading | Always | Unconditional or path-scoped | On-demand |
| Priority | High | High (same) | Lower until invoked |
| Best for | Build commands, architecture | Domain-specific conventions | Task workflows |
| Context cost | Always in context | Conditional when triggered | Only when invoked |

## Best practices

1. One concern per file
2. Use descriptive filenames (`api-validation.md` not `rules1.md`)
3. Start each file with purpose comment
4. Version control rules — review in PRs
5. Keep CLAUDE.md lean — move domain-specific content to rules
6. Prefer path scoping over subdirectory organization
7. Audit with `/memory` to verify what's loaded
