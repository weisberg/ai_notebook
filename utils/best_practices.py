"""
Best-practices engine — opinionated warnings beyond the basic structural validators.
Analyzes artifacts in context: a rule is fine in isolation but risky at count=6.
"""
from __future__ import annotations
import re
from utils.validation import parse_frontmatter, VALID_TOOLS


# ── Skill best practices ──────────────────────────────────────────────────────

def check_skill(content: str) -> list[str]:
    """Return best-practice warnings for a skill file."""
    warnings: list[str] = []
    fm, body = parse_frontmatter(content)

    # Completion criteria
    has_completion = bool(
        re.search(r"complet|done|finish|success|criteria|when.*done", body, re.IGNORECASE)
    )
    if not has_completion:
        warnings.append(
            "No completion criteria found — skills without a clear 'done' condition "
            "tend to run indefinitely or stop prematurely"
        )

    # Allowed-tools restriction
    allowed: list = fm.get("allowed-tools") or fm.get("allowed_tools") or []
    if not allowed:
        warnings.append(
            "No `allowed-tools` restriction — unrestricted skills can use any tool. "
            "Limit to what the skill actually needs"
        )

    # Bash without safety hook
    has_bash = any(str(t).split("(")[0].strip() == "Bash" for t in allowed)
    has_hook = bool(fm.get("hooks"))
    if has_bash and not has_hook:
        warnings.append(
            "Skill uses `Bash` without a safety hook — consider adding a "
            "`bash-safety` PreToolUse hook to block destructive commands"
        )

    # Token budget
    tokens = len(content) // 4
    if tokens > 8000:
        warnings.append(
            f"~{tokens:,} tokens — this skill consumes significant context window on every "
            "invocation. Target < 8K for complex skills, < 2K for lightweight ones"
        )
    elif tokens > 3000:
        warnings.append(
            f"~{tokens:,} tokens — consider trimming. Lightweight skills should stay under 2K"
        )

    # Iron law / non-negotiable constraint
    has_constraint = bool(
        re.search(r"never|must not|do not|forbidden|prohibited|always|required", body, re.IGNORECASE)
    )
    if not has_constraint and len(body) > 500:
        warnings.append(
            "No explicit constraints found — consider adding an 'Iron Law' section "
            "for non-negotiable rules (e.g., 'NO FIXES WITHOUT ROOT CAUSE FIRST')"
        )

    # Phases / structure
    has_phases = bool(re.search(r"^#+\s*(phase|step|section)", body, re.IGNORECASE | re.MULTILINE))
    if not has_phases and len(body) > 800:
        warnings.append(
            "Long skill body with no phases/sections — structured skills with explicit "
            "Phase 1/2/3 headings are easier for Claude to follow reliably"
        )

    return warnings


# ── Hook best practices ───────────────────────────────────────────────────────

def check_hook(content: str, event: str = "") -> list[str]:
    """Return best-practice warnings for a hook script."""
    warnings: list[str] = []

    # PreToolUse hooks must exit 2 to block
    if "PreToolUse" in event or "pre_tool" in content.lower():
        if "exit 2" not in content:
            warnings.append(
                "PreToolUse hook doesn't use `exit 2` — hooks must exit with code 2 "
                "to actually block tool execution. `exit 1` only logs a warning"
            )

    # PostToolUse loggers should truncate
    if "PostToolUse" in event or re.search(r"log|append|write", content, re.IGNORECASE):
        if not re.search(r"head|tail|truncat|cut|[:{}]\d+", content):
            warnings.append(
                "Hook may log unbounded tool output — tool output can be very large. "
                "Truncate with `head -c 4096` or similar to prevent log bloat"
            )

    # Empty command guard
    if len(content.strip()) < 10:
        warnings.append("Hook script appears empty — it will be silently ignored")

    return warnings


# ── Rules best practices ──────────────────────────────────────────────────────

def check_rule(content: str, existing_rules: dict[str, str] | None = None) -> list[str]:
    """Return best-practice warnings for a rule file, with optional plugin context."""
    warnings: list[str] = []
    fm, body = parse_frontmatter(content)

    # Check for generic filename hints (caller passes filename context)
    # (handled in validate_rule already; here we add deeper analysis)

    # Path pattern quality checks
    for path in fm.get("paths") or []:
        path = str(path)
        # Missing tsx alongside ts
        if path.endswith("**/*.ts") and "tsx" not in path:
            warnings.append(
                f"Pattern `{path}` won't match `.tsx` files — use `**/*.{{ts,tsx}}` "
                "if you want both TypeScript variants"
            )
        # Overly broad
        if path in ("**/*", "*"):
            warnings.append(
                f"Pattern `{path}` is too broad — it matches every file, which is "
                "equivalent to an unconditional rule. Narrow the scope"
            )

    # Unconditional rule count in context
    if existing_rules is not None and not fm.get("paths"):
        unconditional_count = sum(
            1 for v in existing_rules.values()
            if not parse_frontmatter(v)[0].get("paths")
        )
        if unconditional_count >= 5:
            warnings.append(
                f"Plugin already has {unconditional_count} unconditional rules — each "
                "unconditional rule consumes instruction budget from the ~100–150 slot cap. "
                "Consider path-scoping this one"
            )

    return warnings


# ── Plugin-level best practices ───────────────────────────────────────────────

def check_plugin(plugin: dict) -> list[str]:
    """Return plugin-wide best-practice warnings (beyond validate_plugin)."""
    warnings: list[str] = []
    artifacts: dict[str, str] = plugin.get("artifacts", {})

    # Hook scripts staged but not wired into settings.json
    hook_keys = {k for k in artifacts if k.startswith("hooks/")}
    settings_content = artifacts.get("settings.json", "{}")
    try:
        import json
        settings_obj = json.loads(settings_content)
    except Exception:
        settings_obj = {}

    wired_hooks: set[str] = set()
    for event_entries in settings_obj.get("hooks", {}).values():
        if isinstance(event_entries, list):
            for entry in event_entries:
                for hook in entry.get("hooks", []):
                    cmd = str(hook.get("command", ""))
                    for k in hook_keys:
                        if k in cmd or k.split("/")[-1] in cmd:
                            wired_hooks.add(k)

    unwired = hook_keys - wired_hooks
    for k in sorted(unwired):
        warnings.append(
            f"`{k}` is staged but not referenced in settings.json hooks — "
            "the hook script won't run until it's wired to a hook event"
        )

    # No README / CLAUDE.md section for a named plugin
    name = plugin.get("name", "").strip()
    if name and name != "My Plugin":
        has_docs = any(
            k in ("CLAUDE.md", "README.md") or "claude-md" in k
            for k in artifacts
        )
        if not has_docs:
            warnings.append(
                "No CLAUDE.md section or README — marketplace plugins need documentation "
                "so users know how to configure and use them"
            )

    # Analytics anti-slop: check data science skills
    ds_skills = {
        k: v for k, v in artifacts.items()
        if k.startswith("skills/") and _is_data_science(v)
    }
    for k, v in ds_skills.items():
        body = parse_frontmatter(v)[1]
        slop_warnings = _check_analytics_slop(k, body)
        warnings.extend(slop_warnings)

    return warnings


def _is_data_science(content: str) -> bool:
    ds_keywords = ("dataset", "dataframe", "pandas", "sql", "eda", "analysis",
                   "correlation", "distribution", "notebook", "jupyter")
    lower = content.lower()
    return any(kw in lower for kw in ds_keywords)


_ANALYTICS_ANTI_SLOP: list[tuple[str, str]] = [
    (r"correlat.*higher|higher.*correlat", "correlation-causation leap"),
    (r"pie.chart|chart.*pie", "pie chart reflex (use bar charts)"),
    (r"total users|total count|absolute number", "vanity metric — always show rates, not just totals"),
    (r"\baverage\b(?!.*median|\bstd\b|\bstdev\b)", "unqualified average — report median and distribution shape too"),
    (r"significant(?!\s+(?:ly|improvement|change|difference))", "p-value parade risk — report effect sizes, not just significance"),
    (r"interesting", "'interesting' without 'actionable' — what would someone do differently?"),
]


def _check_analytics_slop(skill_key: str, body: str) -> list[str]:
    warnings = []
    for pattern, name in _ANALYTICS_ANTI_SLOP:
        if re.search(pattern, body, re.IGNORECASE):
            warnings.append(
                f"`{skill_key}` may encourage the '{name}' anti-pattern — "
                "review against the analytics anti-slop checklist"
            )
    return warnings


# ── Unified surface ───────────────────────────────────────────────────────────

def get_best_practice_warnings(key: str, content: str,
                                plugin: dict | None = None) -> list[str]:
    """Return best-practice warnings for a single artifact, with optional plugin context."""
    if key.startswith("skills/"):
        return check_skill(content)
    if key.startswith("rules/"):
        rules = {k: v for k, v in (plugin or {}).get("artifacts", {}).items()
                 if k.startswith("rules/")} if plugin else None
        return check_rule(content, existing_rules=rules)
    if key.startswith("hooks/"):
        return check_hook(content)
    return []
