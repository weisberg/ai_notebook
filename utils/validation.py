"""
Artifact validators — each returns a list of warning strings.
Used by the workspace dashboard and individual builder pages.
"""
from __future__ import annotations
import re
import json

try:
    import yaml as _yaml

    def _load_yaml(s: str) -> dict:
        return _yaml.safe_load(s) or {}
except ImportError:
    def _load_yaml(s: str) -> dict:  # type: ignore[misc]
        return {}


VALID_TOOLS = {
    "Bash", "Read", "Edit", "Write", "Glob", "Grep",
    "Agent", "WebFetch", "WebSearch", "NotebookEdit",
    "TodoRead", "TodoWrite",
}
_HOOK_EVENTS = {"PreToolUse", "PostToolUse", "Notification", "Stop", "SubagentStop"}
_MEMORY_TYPES = {"user", "feedback", "project", "reference"}


# ── Frontmatter parsing ──────────────────────────────────────────────────────

def parse_frontmatter(content: str) -> tuple[dict, str]:
    """Split YAML frontmatter from body. Returns (fm_dict, body)."""
    stripped = content.lstrip()
    if not stripped.startswith("---"):
        return {}, content
    parts = stripped.split("---", 2)
    if len(parts) < 3:
        return {}, content
    fm = _load_yaml(parts[1])
    return (fm if isinstance(fm, dict) else {}), parts[2].strip()


# ── Individual validators ────────────────────────────────────────────────────

def validate_skill(content: str) -> list[str]:
    warnings: list[str] = []
    fm, body = parse_frontmatter(content)

    if not str(fm.get("description", "")).strip():
        warnings.append("Missing `description` — shown in /help listing")

    if not body.strip():
        warnings.append("Skill body is empty")

    allowed: list = fm.get("allowed-tools") or fm.get("allowed_tools") or []
    for tool in allowed:
        base = str(tool).split("(")[0].strip()
        if base not in VALID_TOOLS and not base.startswith("mcp__"):
            warnings.append(f"Unknown tool `{tool}` in allowed-tools")

    tokens = len(content) // 4
    if tokens > 8000:
        warnings.append(f"~{tokens:,} tokens — will crowd context window (recommended < 8K)")
    elif tokens > 3000:
        warnings.append(f"~{tokens:,} tokens — consider trimming for lightweight skills")

    if "Bash" in allowed and not fm.get("hooks"):
        warnings.append("Uses `Bash` without a safety hook — consider adding a PreToolUse(Bash) hook")

    return warnings


def validate_rule(content: str) -> list[str]:
    warnings: list[str] = []
    fm, body = parse_frontmatter(content)

    if not body.strip():
        warnings.append("Rule body is empty")

    if "globs" in fm and "paths" not in fm:
        warnings.append("Use `paths:` not `globs:` — `globs` is not the documented frontmatter key")

    if "paths" in fm and not isinstance(fm["paths"], list):
        warnings.append(
            "`paths` must be a YAML list, e.g.:\n"
            "paths:\n"
            "  - 'src/**/*.ts'"
        )

    h_count = len(re.findall(r"^#{1,2} ", body, re.MULTILINE))
    if h_count > 3:
        warnings.append(
            f"{h_count} top-level sections — consider splitting into one concern per file"
        )

    instr_count = len(re.findall(r"^\s*[-*•]|\d+\.", body, re.MULTILINE))
    if instr_count > 30:
        warnings.append(
            f"~{instr_count} instructions — keep under ~30 per file for reliable adherence"
        )

    if not fm.get("paths"):
        path_refs = re.findall(r"`[^`]*(?:/|\.ts|\.py|\.tsx|\.js|\.go)[^`]*`", body)
        if path_refs:
            warnings.append(
                "Body references specific file paths — consider adding `paths:` frontmatter "
                "to path-scope this rule and save instruction budget"
            )

    return warnings


def validate_settings(obj: dict) -> list[str]:
    warnings: list[str] = []
    perms = obj.get("permissions", {})

    for key in ("allow", "deny"):
        for rule in perms.get(key, []):
            if not isinstance(rule, str):
                warnings.append(f"Permission rule must be a string, got: {rule!r}")
            elif "(" in rule and not str(rule).rstrip().endswith(")"):
                warnings.append(f"Malformed permission `{rule}` — expected format: `ToolName(pattern)`")

    hooks = obj.get("hooks", {})
    for event, entries in hooks.items():
        if event not in _HOOK_EVENTS:
            warnings.append(
                f"Unknown hook event `{event}` — valid events: {', '.join(sorted(_HOOK_EVENTS))}"
            )
        if isinstance(entries, list):
            for entry in entries:
                for hook in entry.get("hooks", []):
                    if not str(hook.get("command", "")).strip():
                        warnings.append(
                            f"Empty hook command under `{event}` — will be silently ignored"
                        )

    return warnings


def validate_memory(content: str) -> list[str]:
    warnings: list[str] = []
    fm, body = parse_frontmatter(content)

    mem_type = str(fm.get("type", "")).strip()
    if not mem_type:
        warnings.append(
            "Missing `type` frontmatter — must be one of: user, feedback, project, reference"
        )
    elif mem_type not in _MEMORY_TYPES:
        warnings.append(
            f"Invalid type `{mem_type}` — must be one of: {', '.join(sorted(_MEMORY_TYPES))}"
        )

    if mem_type in ("feedback", "project"):
        if "**Why:**" not in body:
            warnings.append("Feedback/project memories should include a `**Why:**` line")
        if "**How to apply:**" not in body:
            warnings.append("Feedback/project memories should include a `**How to apply:**` line")

    if not body.strip():
        warnings.append("Memory body is empty")

    return warnings


def validate_plugin(plugin: dict) -> list[str]:
    warnings: list[str] = []

    if not str(plugin.get("name", "")).strip():
        warnings.append("Plugin has no name")
    if not str(plugin.get("description", "")).strip():
        warnings.append("Plugin has no description — required for marketplace listing")

    artifacts: dict[str, str] = plugin.get("artifacts", {})
    rules = {k: v for k, v in artifacts.items() if k.startswith("rules/")}
    unconditional = sum(
        1 for v in rules.values() if not parse_frontmatter(v)[0].get("paths")
    )
    if unconditional > 5:
        warnings.append(
            f"{unconditional} unconditional rules always load — "
            "consider path-scoping some to save instruction budget"
        )

    # Check skill tool requests against settings allow list
    settings_content = artifacts.get("settings.json", artifacts.get("settings-preset.json", "{}"))
    try:
        settings_obj = json.loads(settings_content)
    except (json.JSONDecodeError, TypeError):
        settings_obj = {}

    allow_rules: list[str] = settings_obj.get("permissions", {}).get("allow", [])
    if allow_rules:
        allowed_bases = {r.split("(")[0].strip() for r in allow_rules}
        for key, content in artifacts.items():
            if key.startswith("skills/"):
                fm, _ = parse_frontmatter(content)
                for tool in fm.get("allowed-tools") or []:
                    base = str(tool).split("(")[0].strip()
                    if base not in allowed_bases:
                        warnings.append(
                            f"`{key}` requests `{tool}` but settings.json doesn't allow it"
                        )
                        break

    return warnings


# ── Router ───────────────────────────────────────────────────────────────────

def validate_artifact(key: str, content: str) -> list[str]:
    """Route to the right validator based on artifact path."""
    if key.startswith("skills/"):
        return validate_skill(content)
    if key.startswith("rules/"):
        return validate_rule(content)
    if key.endswith(".json"):
        try:
            return validate_settings(json.loads(content))
        except json.JSONDecodeError:
            return ["Invalid JSON — cannot validate settings"]
    if key.startswith("memory/"):
        return validate_memory(content)
    return []
