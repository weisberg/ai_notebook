"""
Starter templates and component library data for the plugin studio.
Each StarterTemplate defines a complete plugin with pre-filled artifacts.
"""
from __future__ import annotations
from dataclasses import dataclass, field


@dataclass
class StarterTemplate:
    name: str
    icon: str
    description: str
    category: str
    plugin_name: str
    artifacts: dict[str, str] = field(default_factory=dict)


# ── Skill content helpers ────────────────────────────────────────────────────

_SKILL_REVIEW_PR = """\
---
description: Review a GitHub pull request — fetch the diff, summarize changes, flag issues.
allowed-tools:
  - Bash
  - Read
  - Glob
  - Grep
---

Review the pull request specified in $ARGUMENTS (a PR number or URL).

## Steps

1. Fetch PR metadata:
   `gh pr view $ARGUMENTS --json title,body,number,files,additions,deletions,labels`
2. Fetch the full diff: `gh pr diff $ARGUMENTS`
3. Read the changed files to understand context.
4. Analyze:
   - What problem does this change solve?
   - Are there logic errors or uncovered edge cases?
   - Are there security implications?
   - Are tests present and sufficient?
   - Does the code follow project conventions?
5. Produce a structured review:
   - **Summary**: what changed and why
   - **Concerns** (if any): numbered list, most critical first
   - **Recommendation**: ✅ Approve / 🔄 Request changes / 💬 Needs discussion
"""

_SKILL_SHIP = """\
---
description: Ship the current branch — run checks, create PR, and verify CI.
allowed-tools:
  - Bash
  - Read
  - Edit
  - Glob
  - Grep
---

Deploy the current branch. Use $ARGUMENTS to specify environment (default: staging).

## Pre-flight

1. Confirm branch and no uncommitted changes: `git status`
2. Run the test suite (see build commands in CLAUDE.md)
3. Run the linter (see CLAUDE.md)
4. Scan changed files for TODO/FIXME that block deployment

## Ship

5. Push: `git push origin HEAD`
6. Create PR if none exists: `gh pr create --fill`
7. Wait for CI: `gh pr checks --watch`

## Verify

8. Confirm the change is live in the target environment
9. Report: deployment URL, status, any anomalies observed
"""

_SKILL_INVESTIGATE = """\
---
description: Systematically debug a problem — reproduce, isolate root cause, then fix.
allowed-tools:
  - Bash
  - Read
  - Edit
  - Glob
  - Grep
---

**NO FIXES WITHOUT ROOT CAUSE INVESTIGATION FIRST.**

Investigate the problem described in $ARGUMENTS.

## Phase 1: Reproduce

1. Understand expected vs actual behavior
2. Create a minimal reproduction case
3. Confirm you can reproduce reliably

## Phase 2: Isolate

4. Form a hypothesis about the root cause
5. Trace from the symptom back to the source in the code
6. Use targeted tests, logs, or print statements to confirm or refute
7. Repeat until root cause is confirmed with evidence

## Phase 3: Fix

8. Apply the minimal fix that addresses the root cause
9. Verify the reproduction case no longer fails
10. Check for related issues caused by the same root cause

## Report

Root cause confirmed, fix applied, related issues noted.
"""

_SKILL_EDA = """\
---
description: Systematically explore a new dataset — schema, distributions, quality, hypotheses.
allowed-tools:
  - Bash
  - Read
  - Glob
  - Grep
  - NotebookEdit
---

Perform exploratory data analysis on the dataset described in $ARGUMENTS.

## Phase 1: Schema & Shape

- Row count, column types, primary keys
- Null patterns, cardinality per column
- Date range and granularity

## Phase 2: Univariate Distributions

- Numeric: mean, median, std, skew, outliers (IQR method)
- Categorical: top values, frequency distribution, rare categories
- Temporal: seasonality, trend, gaps

## Phase 3: Relationships

- Correlation matrix (numeric pairs)
- Contingency tables (categorical pairs)

## Phase 4: Data Quality

- Duplicate detection
- Referential integrity (foreign key violations)
- Business rule validation (e.g., end_date > start_date)

## Phase 5: Summary

- Key findings in plain language
- Hypotheses for further investigation
- Data quality issues to resolve before analysis
"""

_SKILL_PRIVACY_AUDIT = """\
---
description: Audit for PII exposure, access control gaps, and data governance issues.
allowed-tools:
  - Bash
  - Read
  - Glob
  - Grep
---

Audit the project in $ARGUMENTS (or current directory) for privacy and data governance issues.

## 1. PII Inventory

Scan for fields containing personally identifiable information:
email, phone, SSN, full name, IP address, device ID, location.

## 2. Access Control Review

- Are permissions scoped to least privilege?
- Are there service accounts with overly broad access?
- Is PII masked in non-production environments?

## 3. Data Retention

- Is data older than the retention policy still queryable?
- Are deletion/anonymization pipelines running on schedule?

## 4. Re-identification Risk

- Can "anonymized" fields be combined to re-identify individuals?
- Are demographic proxies present as features?

## 5. Logging & Auditability

- Are data access events logged?
- Can you reconstruct who accessed what and when?

## Report

Findings list with severity (Critical / High / Medium / Low), description, and remediation.
"""

# ── Rule content helpers ─────────────────────────────────────────────────────

_RULE_CODE_STYLE = """\
# Code Style Guidelines

Apply these conventions across the entire codebase:

- Use 2-space indentation for all files
- Prefer `const` over `let`; avoid `var`
- Use descriptive names — no single-letter variables except loop counters
- Maximum line length: 100 characters
- No trailing whitespace; files end with a single newline
"""

_RULE_TESTING = """\
---
paths:
  - "**/*.test.ts"
  - "**/*.test.tsx"
  - "**/*.spec.ts"
  - "**/*_test.py"
  - "tests/**/*"
---

# Testing Standards

- Test names describe behavior: `should [action] when [condition]`
- One primary assertion per test when possible
- Mock external dependencies; never hit real APIs or databases in unit tests
- Include edge cases: empty inputs, null/undefined, boundary values
- Use `beforeEach` for per-test setup; avoid shared mutable state in `beforeAll`
"""

_RULE_MIGRATIONS = """\
---
paths:
  - "prisma/migrations/**/*"
  - "db/migrations/**/*"
  - "migrations/**/*"
---

# Migration Safety Rules

- Include rollback instructions in a comment block at the top of every migration
- Never delete a column in the same migration that removes the code using it — two deployments
- Add new columns as nullable first, backfill data, then add NOT NULL constraints
- Estimate and document lock time for operations on large tables (> 1M rows)
- Test on a copy of production data before applying
"""

_RULE_NOTEBOOKS = """\
---
paths:
  - "**/*.ipynb"
---

# Notebook Standards

- Notebooks must run top-to-bottom with a clean kernel — no out-of-order cell dependencies
- Pin all random seeds (`random.seed(42)`, `np.random.seed(42)`) for reproducibility
- Document the data source for every dataset loaded: table name, query timestamp, or file path
- Strip outputs before committing to version control
- Each notebook should answer one question — split large analyses into focused notebooks
"""

_RULE_SECURITY = """\
---
paths:
  - "src/auth/**/*"
  - "src/payments/**/*"
  - "src/security/**/*"
---

# Security-Critical Code Rules

- Never log passwords, tokens, card numbers, or other secrets — mask with `[REDACTED]`
- Validate all inputs at function entry, not just at API boundaries
- Use parameterized queries exclusively — no string interpolation in SQL
- All cryptographic operations must use the project's approved library
- Changes here require a `security-review` label on the PR
"""

_RULE_PROJECT_DEFAULTS = """\
# Project Defaults

- Package manager: use only what CLAUDE.md specifies
- All commits must pass CI checks before merge
- No `console.log` / `print` debug statements committed to main
- Prefer explicit over implicit — avoid magic numbers and unexplained constants
"""

# ── Settings presets ─────────────────────────────────────────────────────────

_SETTINGS_READONLY = """\
{
  "permissions": {
    "allow": [
      "Read",
      "Glob",
      "Grep",
      "Bash(git log *)",
      "Bash(git diff *)",
      "Bash(git status)"
    ],
    "deny": [
      "Edit",
      "Write",
      "Bash(rm *)"
    ]
  }
}"""

_SETTINGS_GIT_SAFE = """\
{
  "permissions": {
    "allow": [
      "Bash(git *)",
      "Read",
      "Edit",
      "Write",
      "Glob",
      "Grep"
    ],
    "deny": [
      "Bash(rm -rf *)",
      "Bash(git push --force *)",
      "Bash(git reset --hard *)"
    ]
  }
}"""

_SETTINGS_FULL = """\
{
  "permissions": {
    "allow": [
      "Bash",
      "Read",
      "Edit",
      "Write",
      "Glob",
      "Grep",
      "WebFetch",
      "WebSearch"
    ]
  }
}"""

_SETTINGS_DATA_SCIENCE = """\
{
  "permissions": {
    "allow": [
      "Read",
      "Glob",
      "Grep",
      "Bash(python *)",
      "Bash(jupyter *)",
      "Bash(dbt *)",
      "Bash(git *)",
      "NotebookEdit"
    ],
    "deny": [
      "Bash(rm *)",
      "Bash(INSERT *)",
      "Bash(DELETE *)",
      "Bash(DROP *)"
    ]
  }
}"""

# ── CLAUDE.md section helpers ────────────────────────────────────────────────

_CLAUDE_MD_CODE_REVIEW = """\
## Code Review

This project uses the `/review-pr` skill for pull request reviews.

```bash
# Review a PR
/review-pr 123
```

Code style rules are enforced in `.claude/rules/code-style.md`.
Testing standards apply to all test files (`.claude/rules/testing.md`).
"""

_CLAUDE_MD_DATA_SCIENCE = """\
## Data Science

Use `/eda` to explore new datasets before analysis.

Reproducibility is required: pin environment versions, document data sources, set random seeds.
See `.claude/rules/notebooks.md` for notebook conventions.
"""

# ── Starter templates ─────────────────────────────────────────────────────────

STARTERS: list[StarterTemplate] = [
    StarterTemplate(
        name="Code Review",
        icon="🔍",
        description="PR review with safety guardrails, code style rules, and testing standards.",
        category="Code Quality",
        plugin_name="Code Review Plugin",
        artifacts={
            "skills/review-pr.md": _SKILL_REVIEW_PR,
            "rules/code-style.md": _RULE_CODE_STYLE,
            "rules/testing.md": _RULE_TESTING,
            "settings.json": _SETTINGS_READONLY,
            "claude-md-section.md": _CLAUDE_MD_CODE_REVIEW,
        },
    ),
    StarterTemplate(
        name="Ship & Deploy",
        icon="🚀",
        description="End-to-end deployment workflow with migration safety rules.",
        category="Shipping",
        plugin_name="Ship & Deploy Plugin",
        artifacts={
            "skills/ship.md": _SKILL_SHIP,
            "rules/project-defaults.md": _RULE_PROJECT_DEFAULTS,
            "rules/migrations.md": _RULE_MIGRATIONS,
            "settings.json": _SETTINGS_GIT_SAFE,
        },
    ),
    StarterTemplate(
        name="Investigation",
        icon="🔬",
        description="Systematic debugging — reproduce, isolate root cause, fix.",
        category="Debugging",
        plugin_name="Investigation Plugin",
        artifacts={
            "skills/investigate.md": _SKILL_INVESTIGATE,
            "rules/project-defaults.md": _RULE_PROJECT_DEFAULTS,
            "settings.json": _SETTINGS_FULL,
        },
    ),
    StarterTemplate(
        name="Data Science",
        icon="📊",
        description="Analytics with reproducibility standards, notebook rules, and data governance.",
        category="Data Science",
        plugin_name="Data Science Plugin",
        artifacts={
            "skills/eda.md": _SKILL_EDA,
            "rules/notebooks.md": _RULE_NOTEBOOKS,
            "settings.json": _SETTINGS_DATA_SCIENCE,
            "claude-md-section.md": _CLAUDE_MD_DATA_SCIENCE,
        },
    ),
    StarterTemplate(
        name="Security Audit",
        icon="🛡️",
        description="Privacy audit skill with path-scoped security rules for auth and payment code.",
        category="Security",
        plugin_name="Security Audit Plugin",
        artifacts={
            "skills/privacy-audit.md": _SKILL_PRIVACY_AUDIT,
            "rules/security.md": _RULE_SECURITY,
            "settings.json": _SETTINGS_READONLY,
        },
    ),
    StarterTemplate(
        name="Blank Plugin",
        icon="➕",
        description="Start from scratch with an empty plugin project.",
        category="General",
        plugin_name="My Plugin",
        artifacts={},
    ),
]


# ── Common glob patterns for the Rule builder ────────────────────────────────

COMMON_GLOB_PATTERNS: list[tuple[str, str]] = [
    ("**/*.py",                  "All Python files"),
    ("**/*.ts",                  "All TypeScript files"),
    ("**/*.{ts,tsx}",            "TypeScript + JSX"),
    ("src/api/**/*.ts",          "API source files"),
    ("**/*.test.{ts,js}",        "Test files (TS/JS)"),
    ("**/*_test.py",             "Test files (Python)"),
    ("tests/**/*",               "Tests directory"),
    ("prisma/migrations/**/*",   "Prisma migrations"),
    ("db/migrations/**/*",       "DB migrations"),
    ("src/auth/**/*",            "Auth code"),
    ("src/payments/**/*",        "Payments code"),
    ("src/components/**/*.tsx",  "React components"),
    ("**/*.ipynb",               "Jupyter notebooks"),
    ("**/*.{css,scss,less}",     "Stylesheets"),
    ("Dockerfile*",              "Dockerfiles"),
    ("*.md",                     "Root-level Markdown"),
    ("docs/**/*.md",             "Documentation files"),
]


# ── Permission presets for the Settings builder ──────────────────────────────

PERMISSION_PRESETS: dict[str, dict] = {
    "Read Only": {
        "allow": ["Read", "Glob", "Grep", "Bash(git log *)", "Bash(git diff *)", "Bash(git status)"],
        "deny": ["Edit", "Write", "Bash(rm *)"],
    },
    "Git Safe": {
        "allow": ["Read", "Edit", "Write", "Glob", "Grep", "Bash(git *)"],
        "deny": ["Bash(rm -rf *)", "Bash(git push --force *)", "Bash(git reset --hard *)"],
    },
    "Full Access": {
        "allow": ["Bash", "Read", "Edit", "Write", "Glob", "Grep", "WebFetch", "WebSearch"],
        "deny": [],
    },
    "Data Science": {
        "allow": ["Read", "Glob", "Grep", "Bash(python *)", "Bash(jupyter *)", "NotebookEdit"],
        "deny": ["Bash(rm *)", "Write"],
    },
}
