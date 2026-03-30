"""
Package Builder — assemble a distributable plugin bundle.
Manifest → README → Install script → Multi-host export.
"""
from __future__ import annotations
import json

import streamlit as st
from utils.packaging import (
    build_manifest, build_readme, build_install_script, build_bundle,
    transform_for_host,
)
from utils.wiring import run_wiring_checks, health_score

st.title("Package Builder")
st.caption(
    "Assemble your plugin into a marketplace-ready bundle: "
    "manifest, README, install script, and distributable ZIP."
)

# ── State shim ────────────────────────────────────────────────────────────────

if "plugin" not in st.session_state:
    st.session_state["plugin"] = {"name": "", "version": "0.1.0", "author": "",
                                   "description": "", "tags": "", "category": "General",
                                   "artifacts": {}}
st.session_state["artifacts"] = st.session_state["plugin"]["artifacts"]

plugin: dict = st.session_state["plugin"]
artifacts: dict[str, str] = plugin.get("artifacts", {})

# ── Pre-flight check ──────────────────────────────────────────────────────────

if not plugin.get("name") or not artifacts:
    st.info(
        "Complete your plugin in the **Workspace** first: "
        "give it a name, description, and at least one artifact."
    )
    st.stop()

results = run_wiring_checks(plugin)
passes, warns, fails = health_score(results)

if fails > 0:
    st.error(
        f"Plugin has {fails} critical issue(s) — fix them in **Plugin Preview → Validation** "
        "before packaging."
    )
elif warns > 0:
    st.warning(
        f"Plugin has {warns} warning(s). Review in **Plugin Preview → Validation**. "
        "You can still package, but warnings will appear in the bundle README."
    )
else:
    st.success("All wiring checks passed. Ready to package.")

st.divider()

# ── Tabs ──────────────────────────────────────────════════════════════════════

tab_manifest, tab_readme, tab_install, tab_export, tab_versions, tab_domain_packs = st.tabs([
    "Manifest", "README", "Install Script", "Export Bundle", "Version History", "Domain Packs"
])


# ══════════════════════════════════════════════════════════════════════════════
# Tab 1 — Manifest
# ══════════════════════════════════════════════════════════════════════════════

with tab_manifest:
    st.subheader("manifest.json")
    st.markdown("Auto-generated from your plugin identity. Edit fields in the **Workspace** to update.")

    manifest = build_manifest(plugin)
    manifest_str = json.dumps(manifest, indent=2)

    # Allow inline edits
    edited_manifest = st.text_area(
        "Edit manifest",
        value=manifest_str,
        height=400,
        key="manifest_edit",
    )

    try:
        parsed_manifest = json.loads(edited_manifest)
        st.success("Valid JSON")
    except json.JSONDecodeError as e:
        st.error(f"Invalid JSON: {e}")
        parsed_manifest = manifest

    col_dl, col_stage = st.columns(2)
    with col_dl:
        st.download_button(
            "Download manifest.json",
            data=edited_manifest.encode(),
            file_name="manifest.json",
            mime="application/json",
        )
    with col_stage:
        if st.button("Stage manifest to plugin"):
            artifacts["manifest.json"] = edited_manifest
            st.success("Staged `manifest.json`.")


# ══════════════════════════════════════════════════════════════════════════════
# Tab 2 — README
# ══════════════════════════════════════════════════════════════════════════════

with tab_readme:
    st.subheader("README.md")
    st.markdown(
        "Auto-generated marketplace README with skills list, installation instructions, "
        "and usage examples. Edit before packaging."
    )

    auto_readme = build_readme(plugin)
    edited_readme = st.text_area(
        "Edit README",
        value=auto_readme,
        height=500,
        key="readme_edit",
    )

    st.markdown("**Preview:**")
    st.markdown(edited_readme)

    col_dl2, col_stage2 = st.columns(2)
    with col_dl2:
        st.download_button(
            "Download README.md",
            data=edited_readme.encode(),
            file_name="README.md",
            mime="text/markdown",
        )
    with col_stage2:
        if st.button("Stage README to plugin"):
            artifacts["README.md"] = edited_readme
            st.success("Staged `README.md`.")


# ══════════════════════════════════════════════════════════════════════════════
# Tab 3 — Install Script
# ══════════════════════════════════════════════════════════════════════════════

with tab_install:
    st.subheader("install.sh")
    st.markdown(
        "A shell script that copies all artifacts to their correct locations. "
        "Handles project-level (`.claude/`) and user-global (`~/.claude/`) installs."
    )

    auto_install = build_install_script(plugin)
    edited_install = st.text_area(
        "Edit install script",
        value=auto_install,
        height=400,
        key="install_edit",
    )

    # Show what it will do
    with st.expander("What this script does"):
        skills  = [k for k in artifacts if k.startswith("skills/")]
        rules   = [k for k in artifacts if k.startswith("rules/")]
        hooks   = [k for k in artifacts if k.startswith("hooks/")]
        memory  = [k for k in artifacts if k.startswith("memory/")]
        if skills:
            st.markdown(f"- Copies {len(skills)} skill(s) → `.claude/commands/`")
        if rules:
            unconditional = sum(
                1 for k in rules
                if not __import__("utils.validation", fromlist=["parse_frontmatter"])
                .parse_frontmatter(artifacts[k])[0].get("paths")
            )
            path_scoped = len(rules) - unconditional
            st.markdown(
                f"- Copies {len(rules)} rule(s) → `.claude/rules/` "
                f"({unconditional} unconditional, {path_scoped} path-scoped)"
            )
        if hooks:
            st.markdown(f"- Copies {len(hooks)} hook(s) → `.claude/hooks/` and `chmod +x`")
        if memory:
            st.markdown(f"- Copies {len(memory)} memory file(s) → `.claude/memory/`")
        if "settings.json" in artifacts:
            st.markdown("- Installs `settings.json` (non-destructive merge if one exists)")

    col_dl3, col_stage3 = st.columns(2)
    with col_dl3:
        st.download_button(
            "Download install.sh",
            data=edited_install.encode(),
            file_name="install.sh",
            mime="text/x-shellscript",
        )
    with col_stage3:
        if st.button("Stage install script"):
            artifacts["install.sh"] = edited_install
            st.success("Staged `install.sh`.")


# ══════════════════════════════════════════════════════════════════════════════
# Tab 4 — Export Bundle
# ══════════════════════════════════════════════════════════════════════════════

with tab_export:
    st.subheader("Export Bundle")

    host = st.radio(
        "Target host",
        ["claude_code", "cursor", "codex"],
        format_func=lambda h: {
            "claude_code": "Claude Code — `.claude/` layout",
            "cursor": "Cursor — `.cursor/rules/` layout",
            "codex": "OpenAI Codex — `.agents/` layout, no hooks",
        }[h],
        horizontal=True,
        key="export_host",
    )

    host_notes = {
        "claude_code": "Full fidelity — skills, rules, hooks, settings all included.",
        "cursor": "Skills and rules mapped to `.cursor/rules/`. Hooks and settings not included.",
        "codex": "Skills mapped to `.agents/skills/`. Rules merged into `.agents/instructions.md`. "
                 "Hooks converted to prose safety advisories. Claude-specific frontmatter stripped.",
    }
    st.caption(host_notes[host])

    plugin_name = (plugin.get("name") or "plugin").lower().replace(" ", "-")
    version = plugin.get("version", "0.1.0")
    zip_name = f"{plugin_name}-v{version}-{host}.zip"

    # Preview bundle contents
    transformed = transform_for_host(artifacts, host)
    transformed["manifest.json"] = json.dumps(build_manifest(plugin), indent=2)
    transformed["README.md"] = build_readme(plugin)
    transformed["install.sh"] = build_install_script(plugin)

    with st.expander(f"Bundle contents ({len(transformed)} files)"):
        for path in sorted(transformed):
            tokens = len(transformed[path]) // 4
            st.markdown(f"- `{plugin_name}-v{version}/{path}` (~{tokens:,} tokens)")

    bundle_bytes = build_bundle(plugin, host=host)
    st.download_button(
        label=f"⬇ Download {zip_name}",
        data=bundle_bytes,
        file_name=zip_name,
        mime="application/zip",
        type="primary",
        use_container_width=True,
    )

    st.caption(
        f"Bundle size: {len(bundle_bytes):,} bytes · "
        f"{len(artifacts)} source artifact(s)"
    )


# ══════════════════════════════════════════════════════════════════════════════
# Tab 5 — Domain Packs
# ══════════════════════════════════════════════════════════════════════════════

_DOMAIN_PACKS: list[dict] = [
    {
        "name": "Analytics Pack",
        "icon": "📊",
        "description": (
            "Full analytics workflow: EDA, experiment design, data quality, SQL validation, "
            "privacy audit. Includes reproducibility rules, prod-guard hook, and anti-slop enforcement."
        ),
        "category": "Data Science",
        "tags": "analytics, data-science, eda, sql",
        "skills": ["eda", "experiment", "data-quality", "validate-sql", "privacy-audit", "root-cause"],
        "rule_templates": ["notebooks"],
        "hook_templates": ["prod-guard", "pii-scan"],
        "preset": "Data Science",
    },
    {
        "name": "Security Pack",
        "icon": "🛡️",
        "description": (
            "Security-focused review: CSO skill, privacy audit, dependency checks. "
            "Auth/payments code scoped rules. Bash-safety hook with restrictive permissions."
        ),
        "category": "Security",
        "tags": "security, privacy, auth, payments",
        "skills": ["privacy-audit"],
        "rule_templates": ["security-critical"],
        "hook_templates": ["bash-safety", "pii-scan"],
        "preset": "Read Only",
    },
    {
        "name": "Documentation Pack",
        "icon": "📝",
        "description": (
            "Documentation generation skills. "
            "Read-only permissions — docs Claude can't accidentally break code."
        ),
        "category": "Documentation",
        "tags": "docs, changelog, readme",
        "skills": [],
        "rule_templates": [],
        "hook_templates": [],
        "preset": "Read Only",
    },
    {
        "name": "Code Quality Pack",
        "icon": "🔍",
        "description": (
            "PR review, code style enforcement, testing standards. "
            "Read-only permissions by default — reviews don't modify files."
        ),
        "category": "Code Quality",
        "tags": "code-review, testing, style",
        "skills": [],
        "rule_templates": ["code-style", "testing"],
        "hook_templates": ["bash-safety"],
        "preset": "Read Only",
    },
]

# ══════════════════════════════════════════════════════════════════════════════
# Tab 5 — Version History & Management
# ══════════════════════════════════════════════════════════════════════════════

with tab_versions:
    st.subheader("Version Management")
    st.markdown(
        "Bump the plugin version and snapshot the current state. "
        "Each snapshot stores all artifact content so you can diff versions and generate a changelog."
    )

    # Initialise version history in session state
    if "version_history" not in st.session_state:
        st.session_state["version_history"] = []

    history: list[dict] = st.session_state["version_history"]

    # ── Bump version ─────────────────────────────────────────────────────────

    current_version = plugin.get("version", "0.1.0")
    st.markdown(f"**Current version:** `{current_version}`")

    def _bump(version: str, part: str) -> str:
        parts = version.lstrip("v").split(".")
        while len(parts) < 3:
            parts.append("0")
        major, minor, patch = int(parts[0]), int(parts[1]), int(parts[2])
        if part == "major":
            major += 1; minor = 0; patch = 0
        elif part == "minor":
            minor += 1; patch = 0
        else:
            patch += 1
        return f"{major}.{minor}.{patch}"

    col_major, col_minor, col_patch = st.columns(3)
    for col, part, preview in [
        (col_major, "major", _bump(current_version, "major")),
        (col_minor, "minor", _bump(current_version, "minor")),
        (col_patch, "patch", _bump(current_version, "patch")),
    ]:
        with col:
            if st.button(
                f"Bump {part} → `{preview}`",
                key=f"bump_{part}",
                use_container_width=True,
            ):
                from datetime import datetime as _dt
                import copy as _copy

                # Snapshot current state before bumping
                history.append({
                    "version": current_version,
                    "timestamp": _dt.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
                    "artifacts": _copy.deepcopy(artifacts),
                    "changelog": "",
                })
                plugin["version"] = preview
                st.success(f"Bumped to `{preview}`. Previous state snapshotted.")
                st.rerun()

    # ── Changelog note for latest snapshot ───────────────────────────────────

    if history:
        st.markdown("---")
        st.markdown(f"**Add changelog note for v{history[-1]['version']}:**")
        note = st.text_area(
            "What changed?",
            value=history[-1].get("changelog", ""),
            height=80,
            key="changelog_note",
            placeholder="- Added /review-pr skill\n- Path-scoped testing rule to **/*.test.ts",
        )
        if st.button("Save note", key="save_changelog_note"):
            history[-1]["changelog"] = note
            st.success("Note saved.")

    # ── Generate CHANGELOG.md ─────────────────────────────────────────────────

    if len(history) >= 1:
        st.markdown("---")
        if st.button("Generate CHANGELOG.md", type="primary"):
            import difflib as _difflib

            changelog_lines: list[str] = [
                f"# Changelog — {plugin.get('name', 'Plugin')}\n",
                f"## [{current_version}] — current\n",
            ]

            # Diff current vs last snapshot
            prev = history[-1]
            prev_artifacts: dict = prev.get("artifacts", {})

            added   = sorted(set(artifacts) - set(prev_artifacts))
            removed = sorted(set(prev_artifacts) - set(artifacts))
            changed = sorted(
                k for k in set(artifacts) & set(prev_artifacts)
                if artifacts[k] != prev_artifacts[k]
            )

            if added:
                changelog_lines.append("### Added")
                changelog_lines.extend(f"- `{k}`" for k in added)
                changelog_lines.append("")
            if changed:
                changelog_lines.append("### Changed")
                changelog_lines.extend(f"- `{k}`" for k in changed)
                changelog_lines.append("")
            if removed:
                changelog_lines.append("### Removed")
                changelog_lines.extend(f"- `{k}`" for k in removed)
                changelog_lines.append("")

            # Previous versions
            for snap in reversed(history[:-1]):
                v = snap["version"]
                ts = snap.get("timestamp", "")
                note = snap.get("changelog", "")
                changelog_lines.append(f"## [{v}] — {ts}")
                if note:
                    changelog_lines.append(note)
                changelog_lines.append("")

            changelog_md = "\n".join(changelog_lines)

            st.code(changelog_md, language="markdown")
            col_dl_cl, col_stage_cl = st.columns(2)
            with col_dl_cl:
                st.download_button(
                    "Download CHANGELOG.md",
                    data=changelog_md.encode(),
                    file_name="CHANGELOG.md",
                    mime="text/markdown",
                )
            with col_stage_cl:
                if st.button("Stage CHANGELOG.md"):
                    artifacts["CHANGELOG.md"] = changelog_md
                    st.success("Staged `CHANGELOG.md`.")

    # ── Version history table ─────────────────────────────────────────────────

    if history:
        st.markdown("---")
        st.markdown("### Snapshot history")
        import pandas as _pd
        rows = []
        for snap in reversed(history):
            n = len(snap.get("artifacts", {}))
            rows.append({
                "Version": snap["version"],
                "Snapshotted": snap.get("timestamp", "—"),
                "Artifacts": n,
                "Note": (snap.get("changelog") or "")[:80],
            })
        st.dataframe(_pd.DataFrame(rows), use_container_width=True, hide_index=True)

        if st.button("Clear history", key="clear_history"):
            st.session_state["version_history"] = []
            st.rerun()
    else:
        st.info("No snapshots yet. Bump the version to create the first snapshot.")


# ══════════════════════════════════════════════════════════════════════════════
# Tab 6 — Domain Packs
# ══════════════════════════════════════════════════════════════════════════════

with tab_domain_packs:
    st.markdown(
        "Pre-built plugin configurations for specific domains. "
        "**Load** a domain pack to replace your current plugin with a battle-tested starter."
    )
    st.warning(
        "⚠️ Loading a domain pack **replaces** your current plugin. "
        "Export first if you want to keep your work."
    )

    for pack in _DOMAIN_PACKS:
        with st.container(border=True):
            col_info, col_btn = st.columns([4, 1])
            with col_info:
                st.markdown(f"### {pack['icon']} {pack['name']}")
                st.caption(pack["description"])
                st.markdown(f"`{pack['category']}` · Tags: {pack['tags']}")

                items: list[str] = []
                if pack["skills"]:
                    items.append(f"{len(pack['skills'])} skills")
                if pack["rule_templates"]:
                    items.append(f"{len(pack['rule_templates'])} rules")
                if pack["hook_templates"]:
                    items.append(f"{len(pack['hook_templates'])} hooks")
                items.append(f"**{pack['preset']}** permissions")
                st.markdown(" · ".join(items))

            with col_btn:
                if st.button(
                    "Load pack",
                    key=f"pack_{pack['name']}",
                    use_container_width=True,
                    type="secondary",
                ):
                    # Build artifacts from the pack definition
                    from utils.library import STARTERS, PERMISSION_PRESETS
                    import json as _json

                    new_artifacts: dict[str, str] = {}

                    # Load skills from templates
                    import os as _os
                    templates_dir = _os.path.join(
                        _os.path.dirname(__file__), "..", "templates", "skills"
                    )
                    for slug in pack.get("skills", []):
                        skill_path = _os.path.join(templates_dir, f"{slug}.md")
                        if _os.path.exists(skill_path):
                            with open(skill_path) as f:
                                new_artifacts[f"skills/{slug}.md"] = f.read()

                    # Load rule templates from component library
                    _RULE_BODIES: dict[str, tuple[list[str], str]] = {
                        "code-style": ([], "# Code Style Guidelines\n\n- Use 2-space indentation\n- Prefer `const` over `let`; avoid `var`\n- Maximum line length: 100 characters\n"),
                        "testing": (["**/*.test.{ts,tsx}", "**/*_test.py", "tests/**/*"], "# Testing Standards\n\n- Test names describe behavior: `should [action] when [condition]`\n- One primary assertion per test\n- Mock external dependencies\n"),
                        "security-critical": (["src/auth/**/*", "src/payments/**/*"], "# Security-Critical Code Rules\n\n- Never log secrets — mask with `[REDACTED]`\n- Use parameterized queries exclusively\n- Changes here require `security-review` label\n"),
                        "migration-safety": (["prisma/migrations/**/*", "db/migrations/**/*"], "# Migration Safety Rules\n\n- Include rollback instructions in every migration\n- Add columns as nullable first, then NOT NULL\n"),
                        "notebooks": (["**/*.ipynb"], "# Notebook Standards\n\n- Run top-to-bottom with a clean kernel\n- Pin all random seeds\n- Document all data sources\n"),
                    }
                    for rule_name in pack.get("rule_templates", []):
                        if rule_name in _RULE_BODIES:
                            paths, body = _RULE_BODIES[rule_name]
                            if paths:
                                yaml_list = "\n".join(f'  - "{p}"' for p in paths)
                                content = f"---\npaths:\n{yaml_list}\n---\n\n{body}"
                            else:
                                content = body
                            new_artifacts[f"rules/{rule_name}.md"] = content

                    # Load hook templates
                    _HOOK_SCRIPTS: dict[str, tuple[str, str]] = {
                        "bash-safety": ("PreToolUse", '#!/usr/bin/env bash\nset -e\nINPUT="${CLAUDE_TOOL_INPUT:-}"\nif echo "$INPUT" | grep -qE \'rm\\s+-rf|DROP\\s+TABLE|git\\s+push\\s+--force\'; then\n  echo "BLOCKED" >&2; exit 2\nfi\nexit 0\n'),
                        "pii-scan": ("PostToolUse", '#!/usr/bin/env bash\nOUTPUT="${CLAUDE_TOOL_OUTPUT:-}"\nif echo "$OUTPUT" | grep -qE \'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}\'; then\n  echo "WARNING: Possible PII in output" >&2\nfi\nexit 0\n'),
                        "prod-guard": ("PreToolUse", '#!/usr/bin/env bash\nset -e\nPROD_PATTERNS="${PROD_DB_PATTERNS:-prod|production}"\nINPUT="${CLAUDE_TOOL_INPUT:-}"\nif echo "$INPUT" | grep -qiE "($PROD_PATTERNS)" && echo "$INPUT" | grep -qiE \'\\b(INSERT|UPDATE|DELETE|DROP)\\b\'; then\n  echo "BLOCKED: Production DB write" >&2; exit 2\nfi\nexit 0\n'),
                    }
                    for hook_name in pack.get("hook_templates", []):
                        if hook_name in _HOOK_SCRIPTS:
                            event, script = _HOOK_SCRIPTS[hook_name]
                            new_artifacts[f"hooks/{hook_name}.sh"] = script

                    # Apply permission preset
                    preset_name = pack.get("preset", "Full Access")
                    preset = PERMISSION_PRESETS.get(preset_name, {})
                    settings_obj = {
                        "permissions": {
                            "allow": preset.get("allow", []),
                            "deny": preset.get("deny", []),
                        }
                    }
                    new_artifacts["settings.json"] = _json.dumps(settings_obj, indent=2)

                    st.session_state["plugin"] = {
                        "name": pack["name"],
                        "version": "0.1.0",
                        "author": "",
                        "description": pack["description"],
                        "tags": pack["tags"],
                        "category": pack["category"],
                        "artifacts": new_artifacts,
                    }
                    st.session_state["artifacts"] = new_artifacts
                    st.success(f"Loaded **{pack['name']}** — go to the **Workspace** to review.")
                    st.rerun()
