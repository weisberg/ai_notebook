"""
Component Library — snap-in preambles, hook templates, permission presets,
rule templates, and the CLAUDE.md migration advisor.
"""
from __future__ import annotations
import json
import re

import streamlit as st
from utils.preamble import list_tiers, get_preamble
from utils.library import COMMON_GLOB_PATTERNS, PERMISSION_PRESETS
from utils.validation import parse_frontmatter

st.title("Component Library")
st.caption(
    "Reusable building blocks for your plugin. "
    "Pick what you need and stage it directly into the active plugin."
)

# Ensure plugin state exists
if "plugin" not in st.session_state:
    st.session_state["plugin"] = {"name": "", "version": "0.1.0", "author": "",
                                   "description": "", "tags": "", "category": "General",
                                   "artifacts": {}}
st.session_state["artifacts"] = st.session_state["plugin"]["artifacts"]
artifacts: dict[str, str] = st.session_state["plugin"]["artifacts"]


def _stage(key: str, content: str, label: str) -> None:
    artifacts[key] = content
    st.success(f"Staged `{key}` → open **Workspace** to see it.")


# ── Tabs ──────────────────────────────────────────────────────────────────────

tab_preamble, tab_hooks, tab_presets, tab_rules, tab_advisor = st.tabs(
    ["Preamble Tiers", "Hook Templates", "Permission Presets", "Rule Templates", "CLAUDE.md Advisor"]
)


# ══════════════════════════════════════════════════════════════════════════════
# Tab 1 — Preamble Tiers
# ══════════════════════════════════════════════════════════════════════════════

with tab_preamble:
    st.subheader("Preamble Tiers")
    st.markdown(
        "Composable behavior preambles for skill files. Each tier builds on the previous. "
        "Inject the chosen tier into a skill's preamble section — it replaces the boilerplate "
        "with opinionated guidance on voice, completeness, and task execution."
    )

    tiers = list_tiers()
    tier_labels = [desc for _, desc, _ in tiers]
    chosen_idx = st.radio(
        "Select tier",
        range(len(tiers)),
        format_func=lambda i: tier_labels[i],
        horizontal=False,
    )
    tier_num, tier_desc, tier_tokens = tiers[chosen_idx]

    col_preview, col_info = st.columns([3, 1])
    with col_preview:
        st.code(get_preamble(tier_num), language="markdown")
    with col_info:
        st.metric("Token estimate", f"~{tier_tokens:,}")
        st.markdown("**Sections included:**")
        section_names = {
            1: ["Voice & Format", "Task Completion", "Proactive Behavior"],
            2: ["Voice & Format", "Task Completion", "Proactive Behavior",
                "Asking Questions", "Completeness Principle"],
            3: ["Voice & Format", "Task Completion", "Proactive Behavior",
                "Asking Questions", "Completeness Principle",
                "Repo Ownership", "Search Before Building"],
            4: ["Voice & Format", "Task Completion", "Proactive Behavior",
                "Asking Questions", "Completeness Principle",
                "Repo Ownership", "Search Before Building",
                "Test Failure Triage", "Adversarial Review"],
        }
        for s in section_names.get(tier_num, []):
            st.markdown(f"- {s}")

        st.markdown("---")
        st.markdown(
            "Preambles are injected at the **top** of a skill body under a `## Preamble` heading. "
            "They don't appear in the frontmatter — they're part of the prompt body."
        )

    st.info(
        "To inject this preamble: go to the **Skill Builder**, enable **Section Mode**, "
        "and choose this tier from the Preamble dropdown."
    )


# ══════════════════════════════════════════════════════════════════════════════
# Tab 2 — Hook Templates
# ══════════════════════════════════════════════════════════════════════════════

_HOOK_TEMPLATES: list[dict] = [
    {
        "name": "bash-safety",
        "event": "PreToolUse(Bash)",
        "purpose": "Block destructive shell commands before they execute",
        "filename": "hooks/bash-safety.sh",
        "content": """\
#!/usr/bin/env bash
# bash-safety — PreToolUse(Bash) hook
# Blocks: rm -rf, DROP TABLE, git push --force, git reset --hard
set -e

INPUT="${CLAUDE_TOOL_INPUT:-}"

if echo "$INPUT" | grep -qE 'rm\\s+-rf|DROP\\s+TABLE|git\\s+push\\s+--force|git\\s+reset\\s+--hard'; then
  echo "BLOCKED: Dangerous command pattern detected." >&2
  echo "Command: $INPUT" >&2
  exit 2  # exit 2 = block tool execution
fi

exit 0
""",
    },
    {
        "name": "tool-logger",
        "event": "PostToolUse(*)",
        "purpose": "Append tool calls to a JSONL audit log",
        "filename": "hooks/tool-logger.sh",
        "content": """\
#!/usr/bin/env bash
# tool-logger — PostToolUse(*) hook
# Appends {tool, input_summary, timestamp} to ~/.claude/tool-log.jsonl
set -e

LOG_FILE="${HOME}/.claude/tool-log.jsonl"
TOOL="${CLAUDE_TOOL_NAME:-unknown}"
INPUT_SUMMARY=$(echo "${CLAUDE_TOOL_INPUT:-}" | head -c 256)
TIMESTAMP=$(date -u +"%Y-%m-%dT%H:%M:%SZ")

echo "{\"tool\":\"${TOOL}\",\"input\":$(echo "$INPUT_SUMMARY" | python3 -c 'import json,sys; print(json.dumps(sys.stdin.read()))'),\"ts\":\"${TIMESTAMP}\"}" >> "$LOG_FILE"

exit 0
""",
    },
    {
        "name": "stop-notify",
        "event": "Stop",
        "purpose": "Desktop notification when Claude finishes a task",
        "filename": "hooks/stop-notify.sh",
        "content": """\
#!/usr/bin/env bash
# stop-notify — Stop hook
# Sends a desktop notification when Claude completes a task.
# macOS: uses osascript. Linux: uses notify-send (install libnotify-bin).

TITLE="Claude Code"
MESSAGE="Task completed"

if command -v osascript &>/dev/null; then
  osascript -e "display notification \\"$MESSAGE\\" with title \\"$TITLE\\""
elif command -v notify-send &>/dev/null; then
  notify-send "$TITLE" "$MESSAGE"
fi

exit 0
""",
    },
    {
        "name": "pii-scan",
        "event": "PostToolUse(Write)",
        "purpose": "Scan written files for PII patterns (email, SSN, phone, IP)",
        "filename": "hooks/pii-scan.sh",
        "content": """\
#!/usr/bin/env bash
# pii-scan — PostToolUse(Write) hook
# Warns if written content contains common PII patterns.

OUTPUT="${CLAUDE_TOOL_OUTPUT:-}"

PII_FOUND=0

# Email
if echo "$OUTPUT" | grep -qE '[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}'; then
  echo "WARNING: Possible email address in written output" >&2
  PII_FOUND=1
fi

# SSN (US)
if echo "$OUTPUT" | grep -qE '\\b[0-9]{3}-[0-9]{2}-[0-9]{4}\\b'; then
  echo "WARNING: Possible SSN in written output" >&2
  PII_FOUND=1
fi

# Phone number
if echo "$OUTPUT" | grep -qE '\\b(\\+1[-.]?)?\\(?[0-9]{3}\\)?[-.]?[0-9]{3}[-.]?[0-9]{4}\\b'; then
  echo "WARNING: Possible phone number in written output" >&2
  PII_FOUND=1
fi

# IPv4
if echo "$OUTPUT" | grep -qP '\\b(?:(?:25[0-5]|2[0-4]\\d|[01]?\\d\\d?)\\.){3}(?:25[0-5]|2[0-4]\\d|[01]?\\d\\d?)\\b'; then
  echo "WARNING: Possible IP address in written output" >&2
fi

exit 0  # warn but don't block
""",
    },
    {
        "name": "prod-guard",
        "event": "PreToolUse(Bash)",
        "purpose": "Block INSERT/UPDATE/DELETE/DROP against production schemas",
        "filename": "hooks/prod-guard.sh",
        "content": """\
#!/usr/bin/env bash
# prod-guard — PreToolUse(Bash) hook
# Blocks destructive SQL operations against production databases.
# Set PROD_DB_PATTERNS to a pipe-separated list of production schema/db identifiers.

PROD_PATTERNS="${PROD_DB_PATTERNS:-prod|production|prd}"
INPUT="${CLAUDE_TOOL_INPUT:-}"

if echo "$INPUT" | grep -qiE "($PROD_PATTERNS)" && \\
   echo "$INPUT" | grep -qiE '\\b(INSERT|UPDATE|DELETE|DROP|TRUNCATE|ALTER)\\b'; then
  echo "BLOCKED: Destructive SQL operation against production database." >&2
  echo "Set PROD_DB_PATTERNS env var to configure production identifiers." >&2
  exit 2
fi

exit 0
""",
    },
    {
        "name": "model-gate",
        "event": "PreToolUse(*)",
        "purpose": "Log all tool calls (extend to require confirmation for expensive calls)",
        "filename": "hooks/model-gate.sh",
        "content": """\
#!/usr/bin/env bash
# model-gate — PreToolUse(*) hook
# Logs all tool calls. Extend to block specific tools or require confirmation.

TOOL="${CLAUDE_TOOL_NAME:-unknown}"
INPUT_SUMMARY=$(echo "${CLAUDE_TOOL_INPUT:-}" | head -c 128)
echo "[model-gate] ${TOOL}: ${INPUT_SUMMARY}" >&2

# Example: block WebFetch/WebSearch in sensitive contexts
# if [[ "$TOOL" == "WebFetch" || "$TOOL" == "WebSearch" ]]; then
#   echo "BLOCKED: Network access is disabled in this context." >&2
#   exit 2
# fi

exit 0
""",
    },
]

with tab_hooks:
    st.subheader("Hook Templates")
    st.markdown(
        "Pre-built hook scripts for common governance patterns. "
        "**'Add to plugin'** stages the script and wires it into `settings.json` automatically."
    )

    for hook in _HOOK_TEMPLATES:
        with st.container(border=True):
            col_hdr, col_btn = st.columns([4, 1])
            with col_hdr:
                st.markdown(f"**`{hook['name']}`** — `{hook['event']}`")
                st.caption(hook["purpose"])
            with col_btn:
                if st.button("Add to plugin", key=f"hook_{hook['name']}", use_container_width=True):
                    # Stage the hook script
                    artifacts[hook["filename"]] = hook["content"]
                    # Wire into settings.json
                    settings_raw = artifacts.get("settings.json", "{}")
                    try:
                        settings_obj = json.loads(settings_raw)
                    except json.JSONDecodeError:
                        settings_obj = {}
                    hooks_cfg = settings_obj.setdefault("hooks", {})
                    event_key = hook["event"].split("(")[0]
                    matcher = hook["event"][len(event_key):]  # e.g., (Bash)
                    entry = {
                        "matcher": matcher.strip("()") if matcher else "*",
                        "hooks": [{"type": "command", "command": f"bash .claude/{hook['filename']}"}],
                    }
                    hooks_cfg.setdefault(event_key, []).append(entry)
                    artifacts["settings.json"] = json.dumps(settings_obj, indent=2)
                    st.success(f"Staged `{hook['filename']}` and wired into `settings.json`.")
                    st.rerun()

            with st.expander("View script"):
                st.code(hook["content"], language="bash")


# ══════════════════════════════════════════════════════════════════════════════
# Tab 3 — Permission Presets
# ══════════════════════════════════════════════════════════════════════════════

with tab_presets:
    st.subheader("Permission Presets")
    st.markdown(
        "Apply a preset to `settings.json` in the current plugin. "
        "This replaces the permission section — hooks and other settings are preserved."
    )

    for preset_name, preset in PERMISSION_PRESETS.items():
        with st.container(border=True):
            col_info, col_btn = st.columns([4, 1])
            with col_info:
                st.markdown(f"**{preset_name}**")
                allow_list = preset.get("allow", [])
                deny_list = preset.get("deny", [])
                st.markdown(
                    f"Allow: `{'`, `'.join(allow_list)}`"
                    + (f"  \nDeny: `{'`, `'.join(deny_list)}`" if deny_list else "  \nDeny: *(none)*")
                )
            with col_btn:
                if st.button("Apply preset", key=f"preset_{preset_name}", use_container_width=True):
                    settings_raw = artifacts.get("settings.json", "{}")
                    try:
                        settings_obj = json.loads(settings_raw)
                    except json.JSONDecodeError:
                        settings_obj = {}
                    settings_obj["permissions"] = {
                        "allow": allow_list,
                        "deny": deny_list,
                    }
                    artifacts["settings.json"] = json.dumps(settings_obj, indent=2)
                    st.success(f"Applied **{preset_name}** preset to `settings.json`.")
                    st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# Tab 4 — Rule Templates
# ══════════════════════════════════════════════════════════════════════════════

_RULE_TEMPLATES: list[dict] = [
    {
        "name": "code-style",
        "scope": "Unconditional",
        "paths": [],
        "description": "Formatting, naming conventions, indentation, line length",
        "body": """\
# Code Style Guidelines

- Use 2-space indentation for all files
- Prefer `const` over `let`; avoid `var`
- Use descriptive names — no single-letter variables except loop counters
- Maximum line length: 100 characters
- No trailing whitespace; files end with a single newline
- Prefer explicit over implicit — no magic numbers or unexplained constants
""",
    },
    {
        "name": "testing",
        "scope": "Path-scoped",
        "paths": ["**/*.test.{ts,tsx}", "**/*.spec.ts", "**/*_test.py", "tests/**/*"],
        "description": "Test naming, assertion patterns, mocking rules, edge case coverage",
        "body": """\
# Testing Standards

- Test names describe behavior: `should [action] when [condition]`
- One primary assertion per test when possible
- Mock external dependencies; never hit real APIs or databases in unit tests
- Include edge cases: empty inputs, null/undefined, boundary values
- Use `beforeEach` for per-test setup; avoid shared mutable state in `beforeAll`
- Test the behavior, not the implementation
""",
    },
    {
        "name": "api-validation",
        "scope": "Path-scoped",
        "paths": ["src/api/**/*.ts", "src/handlers/**/*.ts"],
        "description": "Input validation, error response format, HTTP status codes",
        "body": """\
# API Validation Rules

- All endpoints must validate and sanitize input at the handler boundary
- Use the project's standard error response format: `{ error: string, code: string }`
- Return proper HTTP status codes: 400 (bad input), 401 (unauth), 403 (forbidden), 404 (not found)
- Never expose internal stack traces or database error messages to clients
- Log all 5xx errors with request ID, input shape (not values), and stack trace
- Document all endpoints with OpenAPI annotations
""",
    },
    {
        "name": "security-critical",
        "scope": "Path-scoped",
        "paths": ["src/auth/**/*", "src/payments/**/*", "src/security/**/*"],
        "description": "No secret logging, parameterized queries, crypto library rules",
        "body": """\
# Security-Critical Code Rules

- Never log passwords, tokens, card numbers, or other secrets — mask with `[REDACTED]`
- Validate all inputs at function entry, not just at API boundaries
- Use parameterized queries exclusively — no string interpolation in SQL
- All cryptographic operations must use the project's approved library
- Changes in this directory require a `security-review` label on the PR
- Secrets must come from environment variables or the approved secrets manager
""",
    },
    {
        "name": "migration-safety",
        "scope": "Path-scoped",
        "paths": ["prisma/migrations/**/*", "db/migrations/**/*", "migrations/**/*"],
        "description": "Rollback instructions, nullable-first pattern, lock time estimates",
        "body": """\
# Database Migration Safety Rules

- Include rollback instructions in a comment block at the top of every migration
- Never delete a column in the same migration that removes the code using it — two deployments
- Add new columns as nullable first, backfill data, then add NOT NULL constraints
- Estimate and document lock time for operations on large tables (> 1M rows)
- Test on a copy of production data before applying
""",
    },
    {
        "name": "react-components",
        "scope": "Path-scoped",
        "paths": ["src/components/**/*.tsx", "src/screens/**/*.tsx"],
        "description": "Functional components, props interfaces, hooks extraction, memoization",
        "body": """\
# React Component Rules

- Use functional components with hooks exclusively
- Props interfaces go in the same file, exported separately
- Co-locate styles with components
- Extract business logic into custom hooks under `src/hooks/`
- Memoize expensive computations with `useMemo` / `useCallback`
- Avoid prop drilling deeper than 2 levels — use context or state management
""",
    },
    {
        "name": "notebooks",
        "scope": "Path-scoped",
        "paths": ["**/*.ipynb"],
        "description": "Top-to-bottom execution, pinned seeds, data source documentation",
        "body": """\
# Notebook Standards

- Notebooks must run top-to-bottom with a clean kernel — no out-of-order cell dependencies
- Pin all random seeds (`random.seed(42)`, `np.random.seed(42)`) for reproducibility
- Document the data source for every dataset loaded: table name, query timestamp, or file path
- Strip outputs before committing to version control
- Each notebook should answer one question — split large analyses into focused notebooks
""",
    },
]


def _build_rule_output(rule: dict) -> str:
    if rule["paths"]:
        yaml_list = "\n".join(f'  - "{p}"' for p in rule["paths"])
        return f"---\npaths:\n{yaml_list}\n---\n\n{rule['body'].strip()}\n"
    return rule["body"].strip() + "\n"


with tab_rules:
    st.subheader("Rule Templates")
    st.markdown(
        "Pre-built `.claude/rules/` files with appropriate path scoping. "
        "**'Add to plugin'** stages the rule under `rules/<name>.md`."
    )

    for rule in _RULE_TEMPLATES:
        with st.container(border=True):
            col_info, col_btn = st.columns([4, 1])
            with col_info:
                scope_badge = "🔵 Unconditional" if rule["scope"] == "Unconditional" else "🟢 Path-scoped"
                st.markdown(f"**`{rule['name']}`** {scope_badge}")
                st.caption(rule["description"])
                if rule["paths"]:
                    st.markdown(
                        "Paths: " + ", ".join(f"`{p}`" for p in rule["paths"])
                    )
            with col_btn:
                if st.button("Add to plugin", key=f"rule_{rule['name']}", use_container_width=True):
                    key = f"rules/{rule['name']}.md"
                    artifacts[key] = _build_rule_output(rule)
                    st.success(f"Staged `{key}`.")
                    st.rerun()

            with st.expander("Preview"):
                st.code(_build_rule_output(rule), language="markdown")


# ══════════════════════════════════════════════════════════════════════════════
# Tab 5 — CLAUDE.md Migration Advisor
# ══════════════════════════════════════════════════════════════════════════════

_SECTION_HINTS: dict[str, tuple[str, list[str]]] = {
    r"test|spec|unit|integration|coverage": (
        "testing", ["**/*.test.{ts,tsx}", "**/*_test.py", "tests/**/*"]
    ),
    r"api|endpoint|rest|graphql|handler": (
        "api-validation", ["src/api/**/*.ts", "src/handlers/**/*"]
    ),
    r"auth|security|password|token|secret|payment": (
        "security-critical", ["src/auth/**/*", "src/payments/**/*"]
    ),
    r"migrat|database|schema|db|sql": (
        "migration-safety", ["db/migrations/**/*", "prisma/migrations/**/*"]
    ),
    r"react|component|jsx|tsx|hook": (
        "react-components", ["src/components/**/*.tsx"]
    ),
    r"notebook|jupyter|ipynb|pandas|dataframe": (
        "notebooks", ["**/*.ipynb"]
    ),
    r"style|format|lint|indent|naming|convention": (
        "code-style", []
    ),
}


def _analyze_claude_md(content: str) -> list[dict]:
    """
    Parse CLAUDE.md sections and suggest which ones to extract into rules.
    Returns list of {heading, content, suggestion, rule_name, paths}.
    """
    sections = []
    parts = re.split(r"^(#{1,3} .+)$", content, flags=re.MULTILINE)

    # parts: [pre, heading1, body1, heading2, body2, ...]
    i = 1
    while i < len(parts) - 1:
        heading = parts[i].strip()
        body = parts[i + 1].strip()
        i += 2

        if not body:
            continue

        heading_lower = heading.lower()
        body_lower = body.lower()
        combined = heading_lower + " " + body_lower

        suggestion = None
        rule_name = None
        paths: list[str] = []

        for pattern, (rname, rpaths) in _SECTION_HINTS.items():
            if re.search(pattern, combined, re.IGNORECASE):
                suggestion = (
                    f"Extract to `rules/{rname}.md`"
                    + (f" (scoped to `{'`, `'.join(rpaths)}`)" if rpaths else " (unconditional)")
                )
                rule_name = rname
                paths = rpaths
                break

        sections.append({
            "heading": heading,
            "body": body,
            "suggestion": suggestion,
            "rule_name": rule_name,
            "paths": paths,
        })

    return sections


with tab_advisor:
    st.subheader("CLAUDE.md Migration Advisor")
    st.markdown(
        "Paste your existing monolithic `CLAUDE.md` below. The advisor will analyze each "
        "section and suggest which ones to extract into path-scoped `.claude/rules/` files, "
        "saving instruction budget for the rest."
    )

    existing_claude = st.text_area(
        "Paste CLAUDE.md content",
        height=300,
        placeholder="# CLAUDE.md\n\n## Testing\n...\n\n## API Guidelines\n...",
    )

    if existing_claude.strip():
        sections = _analyze_claude_md(existing_claude)

        if not sections:
            st.info("No `##` sections found — add headings to your CLAUDE.md for analysis.")
        else:
            extract_selections: dict[str, bool] = {}
            st.markdown("### Analysis")

            for sec in sections:
                col_hdr, col_badge = st.columns([3, 1])
                with col_hdr:
                    st.markdown(f"**{sec['heading']}**")
                with col_badge:
                    if sec["suggestion"]:
                        extract_selections[sec["heading"]] = st.checkbox(
                            "Extract", key=f"adv_{sec['heading']}", value=True
                        )
                        st.caption(sec["suggestion"])
                    else:
                        st.caption("Keep in CLAUDE.md")
                st.markdown("")

            if st.button("Generate split", type="primary"):
                # Build lean CLAUDE.md
                lean_sections = []
                rule_files: dict[str, str] = {}

                for sec in sections:
                    should_extract = extract_selections.get(sec["heading"], False)
                    if should_extract and sec["rule_name"]:
                        paths = sec["paths"]
                        body = f"# {sec['heading'].lstrip('#').strip()}\n\n{sec['body']}\n"
                        if paths:
                            yaml_list = "\n".join(f'  - "{p}"' for p in paths)
                            rule_content = f"---\npaths:\n{yaml_list}\n---\n\n{body}"
                        else:
                            rule_content = body
                        rule_files[f"rules/{sec['rule_name']}.md"] = rule_content
                        lean_sections.append(
                            f"{sec['heading']}\n\n"
                            f"*See `.claude/rules/{sec['rule_name']}.md`*\n"
                        )
                    else:
                        lean_sections.append(f"{sec['heading']}\n\n{sec['body']}\n")

                lean_claude = "\n---\n\n".join(lean_sections)

                st.markdown("### Generated Files")

                with st.expander("CLAUDE.md (lean)", expanded=True):
                    st.code(lean_claude, language="markdown")
                    if st.button("Stage lean CLAUDE.md"):
                        artifacts["CLAUDE.md"] = lean_claude
                        st.success("Staged lean `CLAUDE.md`.")

                for path, content in rule_files.items():
                    with st.expander(f"`{path}`"):
                        st.code(content, language="markdown")
                        if st.button(f"Stage {path}", key=f"stage_{path}"):
                            artifacts[path] = content
                            st.success(f"Staged `{path}`.")
