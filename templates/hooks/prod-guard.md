---
name: Production Write Guard
type: hook
event: PreToolUse
matcher: Bash
description: Prevents accidental writes to production databases by blocking INSERT, UPDATE, DELETE, DROP, TRUNCATE, and bulk load commands against production schemas.
source: GSTACK_FOR_ANALYTICS.md
---

## Purpose
Reject any command containing write operations against production schemas.

## Blocked patterns
- `INSERT INTO` / `UPDATE` / `DELETE FROM` / `DROP` / `TRUNCATE` against production schemas
- `COPY INTO` / `LOAD DATA` targeting production
- `dbt run --target prod` (without explicit `--select`)

## Allowed operations
- `SELECT`, `EXPLAIN`, `SHOW`, `DESCRIBE` (read-only operations)
- `dbt run --target dev` or `dbt run --target staging`

## Script template

```bash
#!/usr/bin/env bash
# prod-guard.sh — PreToolUse hook for Bash
# Blocks production write operations. Exit 2 = block tool execution.

INPUT="$CLAUDE_TOOL_INPUT"

# Check for production write patterns
if echo "$INPUT" | grep -iE '(INSERT INTO|UPDATE .+ SET|DELETE FROM|DROP TABLE|TRUNCATE|COPY INTO)' | grep -iE '(prod\.|production\.)' > /dev/null 2>&1; then
    echo "BLOCKED: Write operation targeting production detected." >&2
    echo "Use a staging or dev target instead." >&2
    exit 2
fi

# Check for unscoped dbt prod runs
if echo "$INPUT" | grep -iE 'dbt run.*--target prod' | grep -v '\-\-select' > /dev/null 2>&1; then
    echo "BLOCKED: Unscoped dbt run against prod. Use --select to specify models." >&2
    exit 2
fi

exit 0
```
