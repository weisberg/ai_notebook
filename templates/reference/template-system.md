---
name: Template System Architecture
type: reference
domain: general
description: How gstack's template-resolver-generator pipeline works — the build system that produces SKILL.md files from .tmpl templates and TypeScript resolver functions.
source: GSTACK_TEMPLATE_SCRIPTS.md
---

## Overview

SKILL.md files are **generated, not hand-written**. The pipeline:

```
SKILL.md.tmpl (template)
    |
    v
gen-skill-docs.ts (build script)
    |-- reads template
    |-- parses YAML frontmatter (name, tier, benefits-from)
    |-- finds every {{PLACEHOLDER}} token
    |-- calls RESOLVERS[PLACEHOLDER](context) for each
    |-- replaces token with returned Markdown string
    |-- prepends "auto-generated" header
    v
SKILL.md (generated output)
```

## Why generate instead of hand-write?

1. **Shared components.** 15+ skills need the same preamble logic. Write once, inject everywhere.
2. **Multi-host output.** Same template produces different output for Claude Code vs Codex.
3. **Derived from source code.** CLI command reference tables are generated from the command registry.
4. **Freshness enforcement.** CI runs `--dry-run` to verify committed files match templates.

## Core replacement logic

```python
# Python equivalent of the TypeScript regex replacement
import re

def process_template(content: str, ctx: TemplateContext) -> str:
    def replacer(match):
        name = match.group(1)
        resolver = RESOLVERS[name]
        return resolver(ctx)
    return re.sub(r'\{\{(\w+)\}\}', replacer, content)
```

## Template file format

```markdown
---
name: investigate
preamble-tier: 2
version: 1.0.0
description: |
  Systematic debugging with root cause investigation.
allowed-tools:
  - Bash
  - Read
  - Edit
---

{{PREAMBLE}}

# Systematic Debugging

## Iron Law

**NO FIXES WITHOUT ROOT CAUSE INVESTIGATION FIRST.**

...skill-specific content...

{{TEST_FAILURE_TRIAGE}}
```

## The golden rule

Never edit a `SKILL.md` file directly. Edit the `.tmpl` template, run the generator,
commit both files. If you edit the `.md` directly, the next generator run overwrites
your changes.
