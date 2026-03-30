"""
Plugin Preview — simulate what the plugin looks like installed.
Installed file tree, rules load map, token budget, permission matrix, wiring validation.
"""
from __future__ import annotations
import json
import re

import streamlit as st
from utils.validation import parse_frontmatter
from utils.wiring import run_wiring_checks, health_score, matching_rules, _glob_matches

st.title("Plugin Preview")
st.caption(
    "Simulate what your plugin looks like after installation. "
    "Check wiring, validate permissions, and see your token budget."
)

# ── State shim ────────────────────────────────────────────────────────────────

if "plugin" not in st.session_state:
    st.session_state["plugin"] = {"name": "", "version": "0.1.0", "author": "",
                                   "description": "", "tags": "", "category": "General",
                                   "artifacts": {}}
st.session_state["artifacts"] = st.session_state["plugin"]["artifacts"]

plugin: dict = st.session_state["plugin"]
artifacts: dict[str, str] = plugin.get("artifacts", {})

if not artifacts:
    st.info("No artifacts staged yet. Use the **Workspace** and builders to compose a plugin first.")
    st.stop()


# ── Tabs ──────────────────────────────────────────────────────────────────────

tab_tree, tab_rules_map, tab_budget, tab_perms, tab_validate = st.tabs([
    "Installed Files",
    "Rules Load Map",
    "Token Budget",
    "Permission Matrix",
    "Validation Report",
])


# ══════════════════════════════════════════════════════════════════════════════
# Tab 1 — Installed files tree
# ══════════════════════════════════════════════════════════════════════════════

def _installed_path(key: str) -> str:
    """Map artifact key → install path under .claude/."""
    if key == "CLAUDE.md":
        return "CLAUDE.md"
    if key == "settings.json":
        return ".claude/settings.json"
    if key.startswith("skills/"):
        return ".claude/commands/" + key.removeprefix("skills/")
    if key.startswith("rules/"):
        return ".claude/rules/" + key.removeprefix("rules/")
    if key.startswith("hooks/"):
        return ".claude/hooks/" + key.removeprefix("hooks/")
    if key.startswith("memory/"):
        return ".claude/memory/" + key.removeprefix("memory/")
    if "mcp" in key.lower() or "desktop_config" in key:
        return ".mcp.json"
    if "claude-md" in key:
        return "CLAUDE.md  ← section appended"
    return key


with tab_tree:
    plugin_name = plugin.get("name") or "your-plugin"
    st.markdown(f"**Project after installing `{plugin_name}`:**")

    tree_lines: list[str] = []
    # Group by directory
    dirs: dict[str, list[tuple[str, str]]] = {}
    for key in sorted(artifacts):
        installed = _installed_path(key)
        parts = installed.split("/")
        directory = "/".join(parts[:-1]) if len(parts) > 1 else "."
        dirs.setdefault(directory, []).append((parts[-1], key))

    for directory in sorted(dirs):
        if directory == ".":
            for fname, orig_key in dirs[directory]:
                fm, _ = parse_frontmatter(artifacts[orig_key])
                desc = str(fm.get("description", "")).strip()
                suffix = f"  ← {desc}" if desc else ""
                tree_lines.append(f"├── {fname}{suffix}")
        else:
            tree_lines.append(f"├── {directory}/")
            items = dirs[directory]
            for i, (fname, orig_key) in enumerate(items):
                fm, _ = parse_frontmatter(artifacts[orig_key])
                desc = str(fm.get("description", "")).strip()
                suffix = f"  ← {desc}" if desc else ""
                connector = "└──" if i == len(items) - 1 else "├──"
                tree_lines.append(f"│   {connector} {fname}{suffix}")

    tree_text = "\n".join(tree_lines)
    st.code(tree_text, language="text")

    st.markdown("---")
    st.markdown("**Artifact details**")
    for key in sorted(artifacts):
        with st.expander(f"`{_installed_path(key)}`"):
            ext = key.rsplit(".", 1)[-1]
            lang = {"md": "markdown", "json": "json", "sh": "bash"}.get(ext, "text")
            st.code(artifacts[key], language=lang)


# ══════════════════════════════════════════════════════════════════════════════
# Tab 2 — Rules load map
# ══════════════════════════════════════════════════════════════════════════════

with tab_rules_map:
    rule_keys = [k for k in artifacts if k.startswith("rules/")]

    if not rule_keys:
        st.info("No rules staged in this plugin.")
    else:
        st.markdown(
            "Enter a file path to see which rules would activate when Claude opens it. "
            "Unconditional rules always load; path-scoped rules only load on matching paths."
        )

        sample_path = st.text_input(
            "Sample file path",
            placeholder="src/api/users.ts",
            key="rules_map_path",
        )

        # Show all rules with their patterns
        st.markdown("### All rules in this plugin")
        for key in sorted(rule_keys):
            fm, _ = parse_frontmatter(artifacts[key])
            paths = fm.get("paths") or []
            if not paths:
                scope_label = "🔵 Unconditional — always loads"
                is_active = True
            else:
                scope_label = "🟢 Path-scoped: " + ", ".join(f"`{p}`" for p in paths)
                is_active = bool(sample_path and any(
                    _glob_matches(str(p), sample_path) for p in paths
                ))

            with st.container(border=True):
                col_name, col_status = st.columns([4, 1])
                with col_name:
                    st.markdown(f"**`{key}`**")
                    st.caption(scope_label)
                with col_status:
                    if not sample_path:
                        st.markdown("—")
                    elif is_active:
                        st.markdown("✅ **Active**")
                    else:
                        st.markdown("⬜ Dormant")

        if sample_path:
            active = matching_rules(sample_path, artifacts)
            total_rules = len(rule_keys)
            dormant = total_rules - len(active)
            st.success(
                f"For `{sample_path}`: **{len(active)} rule(s) load**, {dormant} stay dormant"
            )


# ══════════════════════════════════════════════════════════════════════════════
# Tab 3 — Token budget
# ══════════════════════════════════════════════════════════════════════════════

with tab_budget:
    st.markdown("### Per-artifact token cost")

    # Compute token costs
    costs: list[tuple[str, int, str]] = []
    for key in sorted(artifacts):
        tokens = len(artifacts[key]) // 4
        fm, _ = parse_frontmatter(artifacts[key])
        paths = fm.get("paths") or []
        load_type = "Conditional" if paths else "Always loaded"
        costs.append((key, tokens, load_type))

    always_tokens = sum(t for _, t, lt in costs if lt == "Always loaded")
    conditional_tokens = sum(t for _, t, lt in costs if lt == "Conditional")
    total_tokens = always_tokens + conditional_tokens

    col1, col2, col3 = st.columns(3)
    col1.metric("Always loaded", f"~{always_tokens:,} tokens")
    col2.metric("Max conditional add", f"~{conditional_tokens:,} tokens")
    col3.metric("Total plugin size", f"~{total_tokens:,} tokens")

    context_window = 200_000
    usage_pct = always_tokens / context_window * 100
    st.progress(min(always_tokens / context_window, 1.0),
                text=f"Always-loaded tokens: {usage_pct:.2f}% of Claude's 200K context window")

    # Artifact breakdown
    st.markdown("---")
    import pandas as pd
    df_data = []
    for key, tokens, load_type in sorted(costs, key=lambda x: -x[1]):
        if tokens < 2000:
            status = "✅ Lightweight"
        elif tokens < 8000:
            status = "⚠️ Medium"
        else:
            status = "🔴 Heavy"
        df_data.append({
            "Artifact": key,
            "Tokens": f"~{tokens:,}",
            "Load": load_type,
            "Status": status,
        })

    st.dataframe(pd.DataFrame(df_data), use_container_width=True, hide_index=True)

    # Instruction budget (unconditional rules)
    st.markdown("### Rule instruction budget")
    rule_budget_rows = []
    total_instructions = 0
    for key in sorted(artifacts):
        if not key.startswith("rules/"):
            continue
        fm, body = parse_frontmatter(artifacts[key])
        paths = fm.get("paths") or []
        instr_count = len(re.findall(r"^\s*[-*•]\s|\d+\.\s", body, re.MULTILINE))
        instr_count = max(instr_count, 1)
        if not paths:
            total_instructions += instr_count
        rule_budget_rows.append({
            "Rule": key,
            "Scope": "Unconditional" if not paths else "Path-scoped",
            "Instructions": instr_count,
            "Counts toward cap": "Yes" if not paths else "No",
        })

    if rule_budget_rows:
        cap = 150
        pct = min(total_instructions / cap * 100, 100)
        color = "normal" if total_instructions < 100 else "inverse"
        st.progress(pct / 100,
                    text=f"~{total_instructions} / {cap} unconditional instruction slots used")
        st.dataframe(pd.DataFrame(rule_budget_rows), use_container_width=True, hide_index=True)
    else:
        st.info("No rules staged.")


# ══════════════════════════════════════════════════════════════════════════════
# Tab 4 — Permission matrix
# ══════════════════════════════════════════════════════════════════════════════

with tab_perms:
    settings_raw = artifacts.get("settings.json", "{}")
    try:
        settings_obj = json.loads(settings_raw)
    except json.JSONDecodeError:
        settings_obj = {}

    perms = settings_obj.get("permissions", {})
    allow_rules: list[str] = perms.get("allow", [])
    deny_rules: list[str] = perms.get("deny", [])

    if not allow_rules and not deny_rules:
        st.warning("No settings.json permissions defined — all tools allowed by default.")
    else:
        allow_bases = {r.split("(")[0].strip() for r in allow_rules}
        deny_bases = {r.split("(")[0].strip() for r in deny_rules}

        st.markdown(f"**Allow:** {', '.join(f'`{r}`' for r in allow_rules) or '*(none)*'}")
        st.markdown(f"**Deny:** {', '.join(f'`{r}`' for r in deny_rules) or '*(none)*'}")
        st.markdown("---")

    # Build skill × tool matrix
    skill_keys = [k for k in artifacts if k.startswith("skills/")]
    if not skill_keys:
        st.info("No skills staged.")
    else:
        st.markdown("### Skill × Tool matrix")
        st.caption("✅ Allowed  🚫 Denied  ⬜ Not in allow list  — Not requested")

        import pandas as pd
        # Collect all tools requested by any skill
        all_tools: set[str] = set()
        skill_tool_map: dict[str, list[str]] = {}
        for key in skill_keys:
            fm, _ = parse_frontmatter(artifacts[key])
            tools = [str(t) for t in (fm.get("allowed-tools") or fm.get("allowed_tools") or [])]
            skill_tool_map[key] = tools
            all_tools.update(t.split("(")[0].strip() for t in tools)

        sorted_tools = sorted(all_tools)
        matrix_rows = []
        for key in skill_keys:
            slug = key.removeprefix("skills/").removesuffix(".md")
            row = {"Skill": f"/{slug}"}
            tool_bases = {t.split("(")[0].strip() for t in skill_tool_map[key]}
            for tool in sorted_tools:
                if tool not in tool_bases:
                    row[tool] = "—"
                elif tool in deny_bases:
                    row[tool] = "🚫"
                elif allow_bases and tool not in allow_bases:
                    row[tool] = "⬜"
                else:
                    row[tool] = "✅"
            matrix_rows.append(row)

        st.dataframe(pd.DataFrame(matrix_rows), use_container_width=True, hide_index=True)


# ══════════════════════════════════════════════════════════════════════════════
# Tab 5 — Validation report
# ══════════════════════════════════════════════════════════════════════════════

with tab_validate:
    results = run_wiring_checks(plugin)
    passes, warns, fails = health_score(results)
    total = len(results)

    score_pct = int((passes + warns * 0.5) / total * 100) if total else 100

    col_score, col_pass, col_warn, col_fail = st.columns(4)
    col_score.metric("Health score", f"{score_pct}%")
    col_pass.metric("✅ Pass", passes)
    col_warn.metric("⚠️ Warn", warns)
    col_fail.metric("🔴 Fail", fails)

    st.progress(score_pct / 100)
    st.markdown("---")

    for result in results:
        icon = {"pass": "✅", "warn": "⚠️", "fail": "🔴"}.get(result.status, "—")
        with st.expander(f"{icon} {result.check}", expanded=result.status != "pass"):
            st.markdown(result.message)
            if result.fix:
                st.info(f"**Fix:** {result.fix}")
            for d in result.detail:
                st.markdown(f"- {d}")
