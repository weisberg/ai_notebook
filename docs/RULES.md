# The `.claude/rules/` Directory in Claude Code

## A Comprehensive Guide to Modular Project Instructions

---

## What It Is

The `.claude/rules/` directory is a modular alternative to monolithic `CLAUDE.md` files for organizing project instructions in Claude Code. Introduced in **v2.0.64**, it allows you to break project-level instructions into multiple focused markdown files that Claude automatically discovers and loads into context. Each file covers a single concern—code style, testing, security, API conventions—and can optionally be scoped to specific file paths using glob patterns.

Rules files load with the **same high priority as CLAUDE.md**. Claude treats these instructions as authoritative context, not suggestions. The key difference from CLAUDE.md is that rules support *conditional loading*: you can make instructions appear only when Claude is working with files that match a glob pattern, keeping irrelevant guidance out of context and preserving token budget for what matters.

---

## Why It Exists: The Priority Saturation Problem

A typical project CLAUDE.md starts small—build commands, naming conventions, a note about the test framework. Over weeks it grows to 300–500 lines covering API design, React patterns, security requirements, database conventions, deployment rules, and more. The problem:

- **Everything loads every session**, whether Claude is editing a button component or writing a database migration.
- **When everything is high priority, nothing is.** Claude's context window has a priority hierarchy, and saturating it with irrelevant high-priority instructions degrades adherence across the board.
- **Research suggests frontier LLMs reliably follow ~150–200 instructions.** Claude Code's system prompt already consumes ~50 of those, leaving you ~100–150 before quality degrades.
- **Merge conflicts multiply.** Three engineers updating one file simultaneously is painful.

The rules directory solves all of these by distributing instructions across targeted files that load only when relevant.

---

## Directory Structure

### Basic Layout

```
your-project/
├── .claude/
│   ├── CLAUDE.md          # Main project instructions (lean routing doc)
│   └── rules/
│       ├── code-style.md  # Formatting and conventions
│       ├── testing.md     # Test requirements and patterns
│       ├── security.md    # Security checklist
│       └── api-design.md  # API endpoint conventions
```

### Nested / Domain-Organized Layout

```
your-project/
├── .claude/
│   ├── CLAUDE.md
│   └── rules/
│       ├── frontend/
│       │   ├── react.md
│       │   └── styles.md
│       ├── backend/
│       │   ├── api.md
│       │   └── database.md
│       ├── infra/
│       │   └── migrations.md
│       └── general.md       # No paths → unconditional
```

All `.md` files are discovered **recursively** through subdirectories. Subdirectories are purely organizational—they don't affect loading behavior. Use them to group related rules for human readability.

### User-Level Rules

Rules can also live at the user level, applying across all projects:

```
~/.claude/
├── CLAUDE.md
└── rules/
    ├── preferences.md     # Personal coding preferences
    └── workflows.md       # Preferred workflows
```

User-level rules load **before** project rules, giving project rules higher priority (project-specific instructions override personal defaults).

---

## How Rules Load

### Unconditional Rules

Any `.md` file in `.claude/rules/` that does **not** have a `paths` field in its YAML frontmatter loads unconditionally at session start. These behave identically to content in `CLAUDE.md`—always present, always high priority.

```markdown
# Code Style Guidelines

Apply these conventions across the entire codebase:
- Use 2-space indentation
- Prefer const over let
- Use descriptive variable names
- Max line length: 100 characters
```

Best for: constraints that apply regardless of what you're working on—formatting rules, naming conventions, error handling philosophy, build commands.

### Conditional (Path-Scoped) Rules

Add YAML frontmatter with a `paths` field to make a rule load only when Claude reads files matching the specified glob patterns:

```markdown
---
paths:
  - "src/api/**/*.ts"
---

# API Development Rules

- All API endpoints must include input validation
- Use the standard error response format from `src/api/errors.ts`
- Include OpenAPI documentation comments above each route handler
- Return proper HTTP status codes (200, 201, 400, 404, 500)
```

This rule activates **only** when Claude reads TypeScript files under `src/api/`. When editing React components or test files, these instructions stay out of context entirely.

### Loading Trigger

Path-scoped rules trigger **when Claude reads files matching the pattern**, not on every tool use. This is an important distinction:

- Opening/reading a matching file → rule loads into context
- The rule then remains available for the duration of that interaction
- Writing/creating a new file that matches the pattern does **not** trigger loading (this is a known limitation—see the Caveats section)

### Memory Hierarchy

Claude Code loads context in a defined order, with more specific sources taking precedence:

```
Enterprise / Managed Policy CLAUDE.md
        ↓
~/.claude/CLAUDE.md (global user)
        ↓
~/.claude/rules/*.md (user-level rules)
        ↓
Project CLAUDE.md (./CLAUDE.md or ./.claude/CLAUDE.md)
        ↓
Project .claude/rules/*.md
        ↓
Subdirectory CLAUDE.md files (on-demand)
        ↓
Your message
```

---

## Glob Pattern Syntax

### Single Pattern

```yaml
---
paths:
  - "src/api/**/*.ts"
---
```

### Multiple Patterns

```yaml
---
paths:
  - "src/api/**/*.ts"
  - "src/handlers/**/*.ts"
---
```

### Brace Expansion

Match multiple extensions or directories in a single pattern:

```yaml
---
paths:
  - "src/**/*.{ts,tsx}"
  - "lib/**/*.ts"
  - "tests/**/*.test.ts"
---
```

- `{ts,tsx}` matches both `.ts` and `.tsx` files
- `{src,lib}` matches both the `src/` and `lib/` directories

### Common Glob Patterns

| Pattern | Matches |
|---|---|
| `**/*.py` | All Python files anywhere in the tree |
| `src/api/**/*.ts` | TypeScript files under `src/api/` |
| `**/*.test.{ts,tsx}` | All TypeScript test files |
| `prisma/migrations/**/*` | Everything under Prisma migrations |
| `*.md` | Markdown files in the project root only |
| `src/components/**/*.tsx` | React component files |
| `**/*.{css,scss,less}` | All stylesheet files |
| `Dockerfile*` | All Dockerfiles in the root |

---

## Practical Examples

### Testing Standards

```markdown
---
paths:
  - "**/*.test.ts"
  - "**/*.spec.ts"
---

# Test Writing Standards

- Use descriptive test names: "should [action] when [condition]"
- One assertion per test when possible
- Mock external dependencies, never real APIs
- Include edge cases: empty inputs, null values, boundaries
- Use `beforeEach` for shared setup, not `beforeAll`
```

### Database Migration Safety

```markdown
---
paths:
  - "prisma/migrations/**/*"
  - "db/migrations/**/*"
---

# Migration Safety Rules

- Always include rollback instructions in a comment block
- Test migrations on a copy of production data first
- Never delete columns in the same migration that removes code using them
- Add columns as nullable first, populate, then add constraints
- Include estimated lock time for large tables
```

### Security-Critical Code

```markdown
---
paths:
  - "src/auth/**/*"
  - "src/payments/**/*"
---

# Security-Critical Code Rules

- Never log sensitive data (passwords, tokens, card numbers)
- Validate all inputs at function boundaries, not just API edges
- Use parameterized queries exclusively—no string interpolation in SQL
- All crypto operations must use the approved library from `src/lib/crypto`
- Require code review from security team (add `security-review` label)
```

### React Component Patterns

```markdown
---
paths:
  - "src/components/**/*.tsx"
  - "src/screens/**/*.tsx"
---

# React Component Rules

- Use functional components with hooks exclusively
- Props interfaces go in the same file, exported separately
- Co-locate styles with components
- Extract business logic into custom hooks under `src/hooks/`
- Memoize expensive computations with useMemo/useCallback
```

### Unconditional Project Defaults

```markdown
# Project Defaults

- Language: TypeScript strict mode
- Package manager: pnpm (never npm or yarn)
- Build: `pnpm build`
- Test: `pnpm test`
- Lint: `pnpm lint`
- All commits must pass CI before merge
```

---

## Symlinks for Shared Rules

The `.claude/rules/` directory supports symlinks, enabling you to share a canonical set of rules across multiple repositories:

```bash
# Symlink an entire shared directory
ln -s ~/shared-claude-rules .claude/rules/shared

# Symlink individual files
ln -s ~/company-standards/security.md .claude/rules/security.md
```

Symlinks are resolved and loaded normally. Circular symlinks are detected and handled gracefully. This pattern is powerful for organizations maintaining company-wide coding standards in a central repository.

---

## Rules vs. CLAUDE.md vs. Skills

| Feature | CLAUDE.md | .claude/rules/ | Skills (.claude/skills/) |
|---|---|---|---|
| **Loading** | Always at session start | Unconditional or path-scoped | On-demand (name + description only at startup) |
| **Priority** | High | High (same as CLAUDE.md) | Lower until explicitly invoked |
| **Scope** | Entire project | Can target specific file patterns | Task-specific workflows |
| **Best for** | Build commands, architecture overview, routing | Domain-specific conventions, file-type rules | Reusable workflows, complex multi-step procedures |
| **Context cost** | Always in context | Conditional rules only when triggered | Full content loads only when invoked |
| **Team sharing** | Version controlled | Version controlled | Version controlled or user-level |

**General guidance:**

- **CLAUDE.md**: Keep lean. Build/test/lint commands, high-level architecture, quality standards that apply everywhere. This is your routing document.
- **Rules**: Domain-specific instructions scoped to where they apply. API patterns for API files, test requirements for test files, migration safety for migration files.
- **Skills**: Task-oriented workflows that don't need to be in context all the time—deployment procedures, code review checklists, documentation generation.

---

## Excluding Rules in Monorepos

In large monorepos, ancestor rules may not be relevant to your subdirectory. The `claudeMdExcludes` setting in `.claude/settings.local.json` lets you skip specific files:

```json
{
  "claudeMdExcludes": [
    "**/monorepo/CLAUDE.md",
    "/home/user/monorepo/other-team/.claude/rules/**"
  ]
}
```

Patterns match against absolute file paths using glob syntax. This can be configured at user, project, or local settings layers. Note: managed policy CLAUDE.md files cannot be excluded.

---

## Known Caveats and Limitations

### Path-Scoped Rules Only Trigger on Read

Path-scoped rules load when Claude *reads* a matching file, not when it *creates* one. If your rule says "add a specific header to new `.md` files," Claude won't see that instruction when creating a new file from scratch because the rule hasn't been triggered yet. Workarounds include placing creation-oriented conventions in an unconditional rule or using a `PostToolUse` hook on Write to force a re-read.

### User-Level Path Scoping

There have been reported issues with `paths:` frontmatter not being respected in user-level rules (`~/.claude/rules/`). Path scoping works reliably in project-level rules (`.claude/rules/`). If you need path-scoped rules at the user level, consider symlinking them into project-level rules directories instead.

### Context Bloat with Many Rules

Without path scoping, rules are unconditional—every `.md` file loads at session start. If you have 28 rule files and none use `paths:` frontmatter, all 28 load every session. Be intentional: use `paths:` to scope rules that don't need to be global, and keep unconditional rules to a minimum.

### Git Worktree Edge Cases

When running Claude Code inside a git worktree, rules files may be loaded from both the parent repository path and the worktree-relative path. The `paths:` frontmatter filtering can behave inconsistently between these two resolution paths—working correctly for the parent but loading unconditionally from the worktree side.

### Frontmatter Key: `paths` Not `globs`

The official documented frontmatter key is `paths`. Some older issues reference `globs` as an alternative key—use `paths` with a YAML list for the most reliable behavior. As of recent releases, the `paths:` frontmatter accepts a standard YAML list of glob strings.

---

## Best Practices

### 1. One Concern Per File

Don't put security rules and styling conventions in the same file. Split them so path scoping and team ownership are clean.

### 2. Use Descriptive Filenames

`api-validation.md` communicates intent instantly. `rules1.md` does not.

### 3. Start Each File with Purpose

A brief comment at the top explaining when the rule applies helps both humans and future auditing:

```markdown
---
paths:
  - "src/api/**/*.ts"
---

# API Validation Rules
<!-- Applies to all API endpoint files. Enforces input validation and error shape. -->
```

### 4. Version Control Your Rules

Rules are code. Review changes in PRs, track history, roll back mistakes.

### 5. Audit Regularly

Run `/memory` in Claude Code to see what's actually loaded in context. Never assume—verify. If rules aren't showing up where you expect, check frontmatter syntax and path patterns.

### 6. Keep CLAUDE.md Lean

Move domain-specific sections out of CLAUDE.md into path-targeted rules. CLAUDE.md should be a slim routing document: build commands, architecture overview, and pointers to rules.

### 7. Watch Your Total Instruction Count

With ~100–150 effective instruction slots available (after Claude Code's system prompt), spreading instructions across many unconditional rule files doesn't save you anything—they all compete for the same attention budget. Path scoping is what actually reduces noise.

### 8. Prefer Path Scoping Over Subdirectory Organization

Subdirectories in `.claude/rules/` are organizational sugar for humans. Only `paths:` frontmatter actually controls when rules load into Claude's context.

---

## Migration Path: From Monolithic CLAUDE.md to Rules

1. **Audit your CLAUDE.md.** Identify sections that apply only to specific file types or directories.
2. **Extract one rule.** Move your most domain-specific section to `.claude/rules/` with appropriate `paths:` frontmatter.
3. **Verify loading.** Start a session, work with matching files, and run `/memory` to confirm the rule loaded.
4. **Iterate.** Extract additional sections one at a time. Keep global concerns (build commands, project overview) in CLAUDE.md.
5. **Trim CLAUDE.md.** Replace extracted sections with a brief pointer if needed, or simply remove them.

The goal is a lean CLAUDE.md that covers what applies everywhere, backed by targeted rule files that load only where they matter.

---

## References

- [Official Claude Code Memory Documentation](https://code.claude.com/docs/en/memory)
- [Claude Code Release Notes](https://releasebot.io/updates/anthropic/claude-code)
- [Claude Code GitHub Issues (rules)](https://github.com/anthropics/claude-code/issues?q=rules)
