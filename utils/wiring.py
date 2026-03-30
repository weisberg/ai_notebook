"""
Cross-artifact wiring validation — checks that all plugin pieces fit together.
Produces a health scorecard with pass/warn/fail per check.
"""
from __future__ import annotations
import json
import re
from dataclasses import dataclass, field
from utils.validation import parse_frontmatter, VALID_TOOLS


@dataclass
class CheckResult:
    check: str
    status: str         # "pass" | "warn" | "fail"
    message: str
    fix: str = ""
    detail: list[str] = field(default_factory=list)


# ── Glob matcher ──────────────────────────────────────────────────────────────

def _glob_matches(pattern: str, path: str) -> bool:
    """Return True if path matches a glob pattern (supports **, *, ?, {a,b})."""
    pattern = pattern.replace("\\", "/")
    path = path.replace("\\", "/")

    # Strip leading ./ from both
    if pattern.startswith("./"):
        pattern = pattern[2:]
    if path.startswith("./"):
        path = path[2:]

    regex_parts: list[str] = []
    i = 0
    while i < len(pattern):
        if pattern[i:i+2] == "**":
            regex_parts.append(".*")
            i += 2
            if i < len(pattern) and pattern[i] == "/":
                i += 1
        elif pattern[i] == "*":
            regex_parts.append("[^/]*")
            i += 1
        elif pattern[i] == "?":
            regex_parts.append("[^/]")
            i += 1
        elif pattern[i] == "{":
            j = pattern.find("}", i)
            if j >= 0:
                alts = [re.escape(a) for a in pattern[i+1:j].split(",")]
                regex_parts.append("(?:" + "|".join(alts) + ")")
                i = j + 1
            else:
                regex_parts.append(re.escape(pattern[i]))
                i += 1
        else:
            regex_parts.append(re.escape(pattern[i]))
            i += 1

    regex = "^" + "".join(regex_parts) + "$"
    return bool(re.match(regex, path))


def matching_rules(file_path: str, artifacts: dict[str, str]) -> list[str]:
    """Return rule artifact keys that would load when `file_path` is opened."""
    active: list[str] = []
    for key, content in artifacts.items():
        if not key.startswith("rules/"):
            continue
        fm, _ = parse_frontmatter(content)
        paths = fm.get("paths") or []
        if not paths:
            active.append(key)  # unconditional
        else:
            if any(_glob_matches(str(p), file_path) for p in paths):
                active.append(key)
    return active


# ── Individual checks ─────────────────────────────────────────────────────────

def _check_permission_alignment(artifacts: dict[str, str]) -> CheckResult:
    """Skills' allowed-tools vs settings.json allow/deny."""
    settings_raw = artifacts.get("settings.json", "{}")
    try:
        settings_obj = json.loads(settings_raw)
    except json.JSONDecodeError:
        settings_obj = {}

    allow_rules: list[str] = settings_obj.get("permissions", {}).get("allow", [])
    deny_rules: list[str] = settings_obj.get("permissions", {}).get("deny", [])

    if not allow_rules and not deny_rules:
        return CheckResult(
            check="Permission alignment",
            status="warn",
            message="No settings.json permissions defined — all tools allowed by default",
            fix="Add a settings.json with explicit allow/deny rules using the Settings builder",
        )

    allow_bases = {r.split("(")[0].strip() for r in allow_rules}
    deny_bases = {r.split("(")[0].strip() for r in deny_rules}

    issues: list[str] = []
    for key, content in artifacts.items():
        if not key.startswith("skills/"):
            continue
        fm, _ = parse_frontmatter(content)
        skill_tools: list = fm.get("allowed-tools") or fm.get("allowed_tools") or []
        for tool in skill_tools:
            base = str(tool).split("(")[0].strip()
            if base in deny_bases:
                issues.append(f"`{key}` requests `{tool}` which is in the deny list")
            elif allow_bases and base not in allow_bases:
                issues.append(f"`{key}` requests `{tool}` but it's not in the allow list")

    if issues:
        return CheckResult(
            check="Permission alignment",
            status="fail",
            message=f"{len(issues)} skill/settings conflict(s)",
            fix="Update settings.json allow list or remove the tool from the skill's allowed-tools",
            detail=issues,
        )
    return CheckResult(check="Permission alignment", status="pass",
                       message="All skill tools are covered by settings.json")


def _check_hook_wiring(artifacts: dict[str, str]) -> CheckResult:
    """Hook scripts staged but not wired in settings.json."""
    hook_keys = [k for k in artifacts if k.startswith("hooks/")]
    if not hook_keys:
        return CheckResult(check="Hook wiring", status="pass",
                           message="No hooks staged — nothing to check")

    settings_raw = artifacts.get("settings.json", "{}")
    try:
        settings_obj = json.loads(settings_raw)
    except json.JSONDecodeError:
        settings_obj = {}

    hooks_cfg: dict = settings_obj.get("hooks", {})
    # Collect all command strings from all hook entries
    all_commands: list[str] = []
    for entries in hooks_cfg.values():
        if isinstance(entries, list):
            for entry in entries:
                for hook in entry.get("hooks", []):
                    all_commands.append(str(hook.get("command", "")))

    unwired: list[str] = []
    for k in hook_keys:
        script_name = k.split("/")[-1]
        if not any(script_name in cmd or k in cmd for cmd in all_commands):
            unwired.append(k)

    if unwired:
        return CheckResult(
            check="Hook wiring",
            status="warn",
            message=f"{len(unwired)} hook script(s) not wired in settings.json",
            fix="Open Component Library → Hook Templates and use 'Add to plugin', "
                "which auto-wires the script into settings.json",
            detail=[f"`{k}` is staged but not referenced in any hook command" for k in unwired],
        )
    return CheckResult(check="Hook wiring", status="pass",
                       message="All hook scripts are wired in settings.json")


def _check_memory_index(artifacts: dict[str, str]) -> CheckResult:
    """Memory files without matching MEMORY.md index entries."""
    memory_files = [k for k in artifacts if k.startswith("memory/") and k != "memory/MEMORY.md"]
    memory_index = artifacts.get("memory/MEMORY.md", artifacts.get("MEMORY.md", ""))

    if not memory_files:
        return CheckResult(check="Memory index", status="pass",
                           message="No memory files staged — nothing to check")

    missing: list[str] = []
    for k in memory_files:
        fname = k.split("/")[-1]
        if fname not in memory_index and k not in memory_index:
            missing.append(k)

    if missing:
        return CheckResult(
            check="Memory index",
            status="warn",
            message=f"{len(missing)} memory file(s) not referenced in MEMORY.md",
            fix="Use the Memory Builder which auto-maintains the MEMORY.md index",
            detail=[f"`{k}` has no entry in MEMORY.md" for k in missing],
        )
    return CheckResult(check="Memory index", status="pass",
                       message="All memory files are indexed in MEMORY.md")


def _check_duplicate_hook_matchers(artifacts: dict[str, str]) -> CheckResult:
    """Two hooks on the same event + matcher — last one wins silently."""
    settings_raw = artifacts.get("settings.json", "{}")
    try:
        settings_obj = json.loads(settings_raw)
    except json.JSONDecodeError:
        return CheckResult(check="Duplicate hook matchers", status="pass",
                           message="No valid settings.json to check")

    hooks_cfg: dict = settings_obj.get("hooks", {})
    seen: dict[str, list[str]] = {}
    for event, entries in hooks_cfg.items():
        if not isinstance(entries, list):
            continue
        for entry in entries:
            matcher = entry.get("matcher", "*")
            key = f"{event}({matcher})"
            cmds = [str(h.get("command", "")) for h in entry.get("hooks", [])]
            seen.setdefault(key, []).extend(cmds)

    dupes = {k: v for k, v in seen.items() if len(v) > 1}
    if dupes:
        detail = [f"`{k}` has {len(v)} commands — last one wins" for k, v in dupes.items()]
        return CheckResult(
            check="Duplicate hook matchers",
            status="warn",
            message=f"{len(dupes)} duplicate hook event+matcher combination(s)",
            fix="Merge duplicate hooks into a single command or use different matchers",
            detail=detail,
        )
    return CheckResult(check="Duplicate hook matchers", status="pass",
                       message="No duplicate hook event+matcher combinations")


def _check_rule_budget(artifacts: dict[str, str]) -> CheckResult:
    """Unconditional rules exceeding the effective instruction cap."""
    unconditional: list[str] = []
    total_instructions = 0

    for key, content in artifacts.items():
        if not key.startswith("rules/"):
            continue
        fm, body = parse_frontmatter(content)
        if not fm.get("paths"):
            unconditional.append(key)
            # Count bullet/numbered instructions
            count = len(re.findall(r"^\s*[-*•]\s|\d+\.\s", body, re.MULTILINE))
            total_instructions += max(count, 1)

    if not unconditional:
        return CheckResult(check="Rule instruction budget", status="pass",
                           message="No unconditional rules — full instruction budget available")

    cap = 150
    if total_instructions > cap:
        return CheckResult(
            check="Rule instruction budget",
            status="fail",
            message=f"~{total_instructions} instructions in {len(unconditional)} unconditional "
                    f"rules — exceeds the ~{cap} effective slot cap",
            fix="Path-scope some rules so they only load when relevant files are opened",
            detail=[f"`{k}`" for k in unconditional],
        )
    if total_instructions > 100:
        return CheckResult(
            check="Rule instruction budget",
            status="warn",
            message=f"~{total_instructions} instructions in {len(unconditional)} unconditional "
                    f"rules — approaching the ~{cap} effective slot cap",
            fix="Consider path-scoping rules that reference specific file types",
            detail=[f"`{k}`" for k in unconditional],
        )
    return CheckResult(
        check="Rule instruction budget",
        status="pass",
        message=f"~{total_instructions} instructions across {len(unconditional)} "
                f"unconditional rule(s) — within budget",
    )


def _check_rule_overlap(artifacts: dict[str, str]) -> CheckResult:
    """Multiple path-scoped rules with overlapping glob patterns."""
    scoped: list[tuple[str, list[str]]] = []
    for key, content in artifacts.items():
        if not key.startswith("rules/"):
            continue
        fm, _ = parse_frontmatter(content)
        paths = [str(p) for p in (fm.get("paths") or [])]
        if paths:
            scoped.append((key, paths))

    overlaps: list[str] = []
    for i in range(len(scoped)):
        for j in range(i + 1, len(scoped)):
            key_a, paths_a = scoped[i]
            key_b, paths_b = scoped[j]
            # Check if any pattern from A could match patterns from B
            for pa in paths_a:
                for pb in paths_b:
                    # Simple heuristic: same extension or one subsumes the other
                    ext_a = pa.rsplit(".", 1)[-1] if "." in pa else ""
                    ext_b = pb.rsplit(".", 1)[-1] if "." in pb else ""
                    if ext_a and ext_a == ext_b and ext_a not in ("*", ""):
                        overlaps.append(
                            f"`{key_a}` and `{key_b}` both match `*.{ext_a}` files"
                        )
                        break

    if overlaps:
        return CheckResult(
            check="Rule pattern overlap",
            status="warn",
            message=f"{len(overlaps)} potentially overlapping rule pattern(s)",
            fix="Review overlapping rules — conflicting instructions for the same files "
                "can cause inconsistent behavior",
            detail=list(dict.fromkeys(overlaps)),  # deduplicate
        )
    return CheckResult(check="Rule pattern overlap", status="pass",
                       message="No overlapping rule patterns detected")


def _check_mcp_dependencies(artifacts: dict[str, str]) -> CheckResult:
    """Skills referencing mcp__ tools without a matching MCP server config."""
    mcp_config_raw = artifacts.get("claude_desktop_config.json",
                                   artifacts.get("mcp-config.json", "{}"))
    try:
        mcp_obj = json.loads(mcp_config_raw)
    except json.JSONDecodeError:
        mcp_obj = {}

    configured_servers = set(mcp_obj.get("mcpServers", {}).keys())

    issues: list[str] = []
    for key, content in artifacts.items():
        if not key.startswith("skills/"):
            continue
        fm, _ = parse_frontmatter(content)
        tools: list = fm.get("allowed-tools") or fm.get("allowed_tools") or []
        for tool in tools:
            tool_str = str(tool)
            if tool_str.startswith("mcp__"):
                # mcp__<server>__<tool>
                parts = tool_str.split("__")
                server_name = parts[1] if len(parts) > 1 else ""
                if server_name and server_name not in configured_servers:
                    issues.append(
                        f"`{key}` requests `{tool}` but MCP server "
                        f"`{server_name}` is not configured"
                    )

    if issues:
        return CheckResult(
            check="MCP dependencies",
            status="warn",
            message=f"{len(issues)} MCP tool reference(s) without server config",
            fix="Add the MCP server configuration using the MCP Server builder",
            detail=issues,
        )
    return CheckResult(check="MCP dependencies", status="pass",
                       message="All MCP tool references have matching server configs "
                               "(or no MCP tools used)")


def _check_manifest_completeness(plugin: dict) -> CheckResult:
    """Plugin manifest has required fields."""
    missing: list[str] = []
    if not str(plugin.get("name", "")).strip():
        missing.append("`name`")
    if not str(plugin.get("description", "")).strip():
        missing.append("`description`")
    if not plugin.get("artifacts"):
        missing.append("at least one artifact")

    if missing:
        return CheckResult(
            check="Manifest completeness",
            status="fail" if "name" in str(missing) else "warn",
            message=f"Missing: {', '.join(missing)}",
            fix="Fill in plugin identity fields in the Workspace dashboard",
            detail=missing,
        )
    return CheckResult(check="Manifest completeness", status="pass",
                       message="Plugin has name, description, and artifacts")


# ── Wiring runner ─────────────────────────────────────────────────────────────

def run_wiring_checks(plugin: dict) -> list[CheckResult]:
    """Run all cross-artifact wiring checks. Returns ordered list of CheckResult."""
    artifacts = plugin.get("artifacts", {})
    return [
        _check_manifest_completeness(plugin),
        _check_permission_alignment(artifacts),
        _check_hook_wiring(artifacts),
        _check_memory_index(artifacts),
        _check_duplicate_hook_matchers(artifacts),
        _check_rule_budget(artifacts),
        _check_rule_overlap(artifacts),
        _check_mcp_dependencies(artifacts),
    ]


def health_score(results: list[CheckResult]) -> tuple[int, int, int]:
    """Return (pass_count, warn_count, fail_count)."""
    passes = sum(1 for r in results if r.status == "pass")
    warns = sum(1 for r in results if r.status == "warn")
    fails = sum(1 for r in results if r.status == "fail")
    return passes, warns, fails
