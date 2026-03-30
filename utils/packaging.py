"""
Packaging utilities — manifest builder, README generator, install script,
bundle ZIP, and multi-host transforms.
"""
from __future__ import annotations
import io
import json
import re
import zipfile
from utils.validation import parse_frontmatter


# ── Manifest ──────────────────────────────────────────────────────────────────

def build_manifest(plugin: dict) -> dict:
    """Generate manifest.json dict from plugin state."""
    artifacts: dict[str, str] = plugin.get("artifacts", {})

    skills   = [k for k in artifacts if k.startswith("skills/")]
    rules    = [k for k in artifacts if k.startswith("rules/")]
    hooks    = [k for k in artifacts if k.startswith("hooks/")]
    memory   = [k for k in artifacts if k.startswith("memory/")]
    settings = next((k for k in artifacts if k.endswith(".json") and "settings" in k), None)
    claude_md_section = next(
        (k for k in artifacts if "claude-md" in k or k == "CLAUDE.md"), None
    )

    # Detect MCP server deps from skill allowed-tools
    mcp_servers: list[str] = []
    for content in [artifacts[k] for k in skills]:
        fm, _ = parse_frontmatter(content)
        for tool in (fm.get("allowed-tools") or fm.get("allowed_tools") or []):
            tool_str = str(tool)
            if tool_str.startswith("mcp__"):
                parts = tool_str.split("__")
                if len(parts) > 1 and parts[1] not in mcp_servers:
                    mcp_servers.append(parts[1])

    manifest: dict = {
        "name": plugin.get("name", ""),
        "version": plugin.get("version", "0.1.0"),
        "author": plugin.get("author", ""),
        "description": plugin.get("description", ""),
        "category": plugin.get("category", "General"),
        "tags": [t.strip() for t in plugin.get("tags", "").split(",") if t.strip()],
        "artifacts": {
            "skills": skills,
            "rules": rules,
            "hooks": hooks,
            "memory": memory,
        },
    }
    if settings:
        manifest["artifacts"]["settings"] = settings
    if claude_md_section:
        manifest["artifacts"]["claude_md_section"] = claude_md_section
    if mcp_servers:
        manifest["dependencies"] = {"mcp_servers": mcp_servers}

    return manifest


# ── README ────────────────────────────────────────────────────────────────────

def build_readme(plugin: dict) -> str:
    """Auto-generate a marketplace README.md from plugin metadata."""
    artifacts: dict[str, str] = plugin.get("artifacts", {})
    name = plugin.get("name") or "My Plugin"
    version = plugin.get("version", "0.1.0")
    description = plugin.get("description") or "A Claude Code plugin."
    category = plugin.get("category", "General")
    tags = [t.strip() for t in plugin.get("tags", "").split(",") if t.strip()]
    author = plugin.get("author", "")

    tag_badges = " ".join(f"`{t}`" for t in tags) if tags else ""

    # Collect artifact summaries
    skill_lines: list[str] = []
    for k in sorted(artifacts):
        if not k.startswith("skills/"):
            continue
        fm, _ = parse_frontmatter(artifacts[k])
        slug = k.removeprefix("skills/").removesuffix(".md")
        desc = str(fm.get("description", "")).strip()
        skill_lines.append(f"- **`/{slug}`** — {desc or 'No description'}")

    rule_lines: list[str] = []
    for k in sorted(artifacts):
        if not k.startswith("rules/"):
            continue
        fname = k.removeprefix("rules/")
        fm, _ = parse_frontmatter(artifacts[k])
        paths = fm.get("paths") or []
        scope = f"path-scoped to `{'`, `'.join(str(p) for p in paths[:2])}`" if paths else "unconditional"
        rule_lines.append(f"- **`{fname}`** ({scope})")

    hook_lines = [f"- `{k.removeprefix('hooks/')}`" for k in sorted(artifacts) if k.startswith("hooks/")]

    sections: list[str] = [
        f"# {name}",
        f"**v{version}**  `{category}` {tag_badges}",
        "",
        description,
    ]

    if author:
        sections.append(f"\nAuthor: {author}")

    sections.append("\n## What's Included")
    if skill_lines:
        sections.append("\n### Skills\n" + "\n".join(skill_lines))
    if rule_lines:
        sections.append("\n### Rules\n" + "\n".join(rule_lines))
    if hook_lines:
        sections.append("\n### Hooks\n" + "\n".join(hook_lines))

    sections.append("""
## Installation

```bash
# Clone or download this plugin, then:
bash install.sh

# Or install to a specific project:
bash install.sh --project /path/to/project
```""")

    if skill_lines:
        sections.append("\n## Usage\n")
        for k in sorted(artifacts):
            if not k.startswith("skills/"):
                continue
            slug = k.removeprefix("skills/").removesuffix(".md")
            fm, _ = parse_frontmatter(artifacts[k])
            desc = str(fm.get("description", "")).strip()
            sections.append(f"### `/{slug}`\n{desc or 'No description.'}\n\n```\n/{slug} [arguments]\n```")

    settings_content = artifacts.get("settings.json", "")
    if settings_content:
        try:
            s = json.loads(settings_content)
            allow = s.get("permissions", {}).get("allow", [])
            deny = s.get("permissions", {}).get("deny", [])
            if allow or deny:
                sections.append("\n## Permissions\n")
                if allow:
                    sections.append("**Allowed:** " + ", ".join(f"`{t}`" for t in allow))
                if deny:
                    sections.append("**Denied:** " + ", ".join(f"`{t}`" for t in deny))
        except json.JSONDecodeError:
            pass

    sections.append("\n---\n*Generated by Claude Code Plugin Studio*")
    return "\n".join(sections) + "\n"


# ── Install script ────────────────────────────────────────────────────────────

def build_install_script(plugin: dict) -> str:
    """Generate install.sh that copies artifacts to the correct locations."""
    artifacts: dict[str, str] = plugin.get("artifacts", {})
    name = plugin.get("name") or "plugin"

    skills  = sorted(k for k in artifacts if k.startswith("skills/"))
    rules   = sorted(k for k in artifacts if k.startswith("rules/"))
    hooks   = sorted(k for k in artifacts if k.startswith("hooks/"))
    memory  = sorted(k for k in artifacts if k.startswith("memory/"))
    has_settings = "settings.json" in artifacts
    has_claude_md = any("claude-md" in k or k == "CLAUDE.md" for k in artifacts)

    lines: list[str] = [
        "#!/usr/bin/env bash",
        f"# install.sh — {name} Claude Code Plugin",
        "# Usage: bash install.sh [--project /path/to/project]",
        "set -euo pipefail",
        "",
        'SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"',
        'PROJECT_DIR="${1:-}"',
        "",
        "# Determine install target",
        'if [[ "$*" == *"--project"* ]]; then',
        '  shift',
        '  TARGET="$1/.claude"',
        'elif [[ -d ".git" ]]; then',
        '  TARGET="$(pwd)/.claude"',
        'else',
        '  TARGET="${HOME}/.claude"',
        'fi',
        "",
        'echo "Installing to: $TARGET"',
        'mkdir -p "$TARGET"',
    ]

    if skills:
        lines += [
            "",
            "# Skills",
            'mkdir -p "$TARGET/commands"',
        ]
        for k in skills:
            fname = k.split("/", 1)[1]
            lines.append(f'cp "$SCRIPT_DIR/{k}" "$TARGET/commands/{fname}"')

    if rules:
        lines += [
            "",
            "# Rules",
            'mkdir -p "$TARGET/rules"',
        ]
        for k in rules:
            fname = k.split("/", 1)[1]
            lines.append(f'cp "$SCRIPT_DIR/{k}" "$TARGET/rules/{fname}"')

    if hooks:
        lines += [
            "",
            "# Hooks",
            'mkdir -p "$TARGET/hooks"',
        ]
        for k in hooks:
            fname = k.split("/", 1)[1]
            lines.append(f'cp "$SCRIPT_DIR/{k}" "$TARGET/hooks/{fname}"')
            lines.append(f'chmod +x "$TARGET/hooks/{fname}"')

    if memory:
        lines += [
            "",
            "# Memory",
            'mkdir -p "$TARGET/memory"',
        ]
        for k in memory:
            fname = k.split("/", 1)[1]
            lines.append(f'cp "$SCRIPT_DIR/{k}" "$TARGET/memory/{fname}"')

    if has_settings:
        lines += [
            "",
            "# Settings (non-destructive merge)",
            'SETTINGS_FILE="$TARGET/settings.json"',
            'if [[ -f "$SETTINGS_FILE" ]]; then',
            '  echo "settings.json exists — merging permissions (manual review recommended)"',
            '  echo "Plugin settings: $SCRIPT_DIR/settings.json"',
            'else',
            '  cp "$SCRIPT_DIR/settings.json" "$SETTINGS_FILE"',
            'fi',
        ]

    if has_claude_md:
        lines += [
            "",
            "# CLAUDE.md section",
            'CLAUDE_MD="$(pwd)/CLAUDE.md"',
            'SECTION_FILE="$SCRIPT_DIR/claude-md-section.md"',
            '[[ -f "$SCRIPT_DIR/CLAUDE.md" ]] && SECTION_FILE="$SCRIPT_DIR/CLAUDE.md"',
            'if [[ -f "$SECTION_FILE" ]]; then',
            '  if [[ -f "$CLAUDE_MD" ]] && grep -q "$(head -1 "$SECTION_FILE")" "$CLAUDE_MD"; then',
            '    echo "CLAUDE.md section already present — skipping"',
            '  else',
            '    echo "" >> "$CLAUDE_MD"',
            '    cat "$SECTION_FILE" >> "$CLAUDE_MD"',
            '    echo "Appended section to CLAUDE.md"',
            '  fi',
            'fi',
        ]

    # Summary
    skill_count = len(skills)
    rule_count = len(rules)
    hook_count = len(hooks)

    lines += [
        "",
        "echo ''",
        f'echo "✓ {name} installed successfully"',
        f'echo "  Skills:  {skill_count}"',
        f'echo "  Rules:   {rule_count}"',
        f'echo "  Hooks:   {hook_count}"',
    ]

    return "\n".join(lines) + "\n"


# ── Multi-host transforms ─────────────────────────────────────────────────────

def transform_for_host(artifacts: dict[str, str], host: str) -> dict[str, str]:
    """
    Transform artifact paths and content for a specific host target.

    Hosts: "claude_code" | "cursor" | "codex"
    """
    if host == "claude_code":
        return dict(artifacts)

    result: dict[str, str] = {}

    for key, content in artifacts.items():
        if host == "cursor":
            # Map .claude/rules/*.md → .cursor/rules/*.md
            if key.startswith("rules/"):
                new_key = ".cursor/rules/" + key.removeprefix("rules/")
                result[new_key] = content
            elif key.startswith("skills/"):
                # Skills → .cursor/rules/ (Cursor uses rules for commands)
                fname = key.removeprefix("skills/")
                fm, body = parse_frontmatter(content)
                desc = str(fm.get("description", "")).strip()
                # Strip Claude-specific frontmatter, keep as plain rule
                result[f".cursor/rules/{fname}"] = f"# {desc}\n\n{body}" if desc else body
            elif key == "settings.json":
                # Cursor uses .cursorrules file, not settings.json
                pass
            else:
                result[key] = content

        elif host == "codex":
            # OpenAI Codex: strip Claude frontmatter, merge rules into instructions
            if key.startswith("skills/"):
                fname = key.removeprefix("skills/")
                fm, body = parse_frontmatter(content)
                desc = str(fm.get("description", "")).strip()
                # Remove allowed-tools (Codex doesn't support), keep body
                clean = f"# {desc}\n\n{body}" if desc else body
                result[f".agents/skills/{fname}"] = clean
            elif key.startswith("rules/"):
                # Rules get merged into a single .agents/instructions.md
                result.setdefault(".agents/instructions.md", "# Project Instructions\n\n")
                fm, body = parse_frontmatter(content)
                result[".agents/instructions.md"] += body + "\n\n"
            elif key.startswith("hooks/"):
                # Codex has no hook system — convert to "Safety Advisory" prose
                hook_name = key.removeprefix("hooks/").removesuffix(".sh")
                advisory = (
                    f"## Safety Advisory: {hook_name}\n\n"
                    "The following operations are restricted in this environment:\n\n"
                )
                # Extract blocked patterns from the script
                blocks = re.findall(r"# Blocks?:?\s*(.+)", content)
                for b in blocks:
                    advisory += f"- {b.strip()}\n"
                result.setdefault("safety-advisory.md", "")
                result["safety-advisory.md"] += advisory + "\n"
            elif key != "settings.json":
                result[key] = content

    return result


# ── Bundle ZIP ────────────────────────────────────────────────────────────────

def build_bundle(plugin: dict, host: str = "claude_code") -> bytes:
    """Pack the plugin into a distributable ZIP archive."""
    artifacts = plugin.get("artifacts", {})
    name = (plugin.get("name") or "plugin").lower().replace(" ", "-")
    version = plugin.get("version", "0.1.0")
    prefix = f"{name}-v{version}/"

    transformed = transform_for_host(artifacts, host)

    # Add generated files
    transformed["manifest.json"] = json.dumps(build_manifest(plugin), indent=2)
    transformed["README.md"] = build_readme(plugin)
    transformed["install.sh"] = build_install_script(plugin)

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for path, content in sorted(transformed.items()):
            zf.writestr(prefix + path, content)

    return buf.getvalue()
