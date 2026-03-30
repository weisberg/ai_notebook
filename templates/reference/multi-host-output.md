---
name: Multi-Host Output
type: reference
domain: general
description: How the same template produces different output for Claude Code vs OpenAI Codex vs Cursor — path rewriting, frontmatter stripping, and safety inlining.
source: GSTACK_TEMPLATE_SCRIPTS.md
---

## Host-specific paths

```python
HOST_PATHS = {
    "claude": {
        "skill_root": "~/.claude/skills/gstack",
        "bin_dir":     "~/.claude/skills/gstack/bin",
    },
    "codex": {
        "skill_root": "$GSTACK_ROOT",
        "bin_dir":     "$GSTACK_BIN",
    },
}
```

## Transformations when targeting Codex

### 1. Output path changes
- Claude: `ship/SKILL.md` (next to the template)
- Codex: `.agents/skills/gstack-ship/SKILL.md` (in the Codex agents directory)

### 2. Frontmatter is stripped
Claude's frontmatter has `allowed-tools`, `hooks`, `version`, `preamble-tier`.
Codex doesn't understand these. Strip everything except `name` and `description`,
enforce Codex's 1024-char description limit.

### 3. Filesystem paths are rewritten
Every hardcoded `~/.claude/skills/gstack` path in generated content is replaced
with `$GSTACK_ROOT` (a shell variable Codex resolves at runtime).

### 4. Hook safety is inlined as prose
Claude Code has a hooks system (PreToolUse hooks that run shell scripts before
tools execute). Codex doesn't. When building for Codex:
- Read hook definitions from the template's frontmatter
- Generate a prose "Safety Advisory" paragraph describing what the hooks would have done
- Insert it at the top of the skill body
- Safety guidance becomes prose instructions rather than enforced hooks

### 5. OpenAI metadata is generated
Each Codex skill gets an `agents/openai.yaml` with display name and short description
for Codex's skill discovery UI.

## Targeting Cursor

- CLAUDE.md equivalent → `.cursorrules` file
- Skills → entries in `.cursor/rules/` directory
- No hook system — safety guidance is prose only
- No frontmatter — content only

## The dry-run / freshness check

```bash
gen-skill-docs --dry-run
# FRESH: ship/SKILL.md
# FRESH: review/SKILL.md
# STALE: investigate/SKILL.md    <- template changed, .md not regenerated
```

If any file is stale, exit code 1. CI uses this to block merges where someone
edited a `.tmpl` but forgot to regenerate.
