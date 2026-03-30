"""
AI Agent Plugin Studio — entry point and navigation hub.
"""
from __future__ import annotations

import streamlit as st

st.set_page_config(
    page_title="Claude Code Plugin Studio",
    page_icon="🎨",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Session state init ────────────────────────────────────────────────────────

if "plugin" not in st.session_state:
    st.session_state["plugin"] = {
        "name": "",
        "version": "0.1.0",
        "author": "",
        "description": "",
        "tags": "",
        "category": "General",
        "artifacts": {},
    }

# Backward-compat shim so existing builder pages keep working
st.session_state["artifacts"] = st.session_state["plugin"]["artifacts"]

# ── Navigation ────────────────────────────────────────────────────────────────

# Plugin
workspace       = st.Page("pages/workspace.py",          title="Workspace",        icon="🏠", default=True)
package_builder = st.Page("pages/package_builder.py",    title="Package",          icon="🗜️")

# Builders
skill           = st.Page("pages/3_Skill.py",            title="Skill",            icon="⚡")
rule            = st.Page("pages/rule.py",               title="Rule",             icon="📏")
hook            = st.Page("pages/hook.py",               title="Hook Script",      icon="🪝")
claude_md       = st.Page("pages/1_CLAUDE_md.py",        title="CLAUDE.md",        icon="📋")
memory          = st.Page("pages/4_Memory.py",           title="Memory",           icon="🧠")
settings        = st.Page("pages/5_Settings.py",         title="Settings",         icon="⚙️")
mcp             = st.Page("pages/6_MCP_Server.py",       title="MCP Server",       icon="🔌")
system_prompt   = st.Page("pages/2_System_Prompt.py",    title="System Prompt",    icon="💬")

# Library
component_lib   = st.Page("pages/component_library.py",  title="Components",       icon="🧩")
skill_lib       = st.Page("pages/skill_library.py",      title="Skill Reference",  icon="📚")

# Tools
preview         = st.Page("pages/plugin_preview.py",     title="Preview",          icon="👁")
export          = st.Page("pages/7_Export.py",           title="Export ZIP",       icon="📦")

nav = st.navigation(
    {
        "Plugin":   [workspace, package_builder],
        "Builders": [skill, rule, hook, claude_md, memory, settings, mcp, system_prompt],
        "Library":  [component_lib, skill_lib],
        "Tools":    [preview, export],
    }
)

# ── Sidebar: plugin summary ───────────────────────────────────────────────────

with st.sidebar:
    plugin = st.session_state["plugin"]
    plugin_name = plugin.get("name") or "Untitled Plugin"
    artifact_count = len(plugin.get("artifacts", {}))
    st.markdown(f"**{plugin_name}**")
    st.caption(f"{artifact_count} artifact{'s' if artifact_count != 1 else ''} staged")

nav.run()
