"""
Builder: Claude Code settings.json
"""

import json
import streamlit as st
from utils.export import to_download_bytes, pretty_json

st.title("Settings Builder")
st.caption(
    "Generate a `settings.json` for Claude Code — controlling permissions, hooks, and environment variables. "
    "Place it at `~/.claude/settings.json` (user-level) or `.claude/settings.json` (project-level)."
)

HOOK_EVENTS = ["PreToolUse", "PostToolUse", "Notification", "Stop", "SubagentStop"]

col_form, col_preview = st.columns([1, 1], gap="large")

with col_form:
    st.subheader("Permissions")
    allow_raw = st.text_area(
        "Allow rules (one per line)",
        height=80,
        placeholder="Bash(git *)\nRead\nEdit",
    )
    deny_raw = st.text_area(
        "Deny rules (one per line)",
        height=80,
        placeholder="Bash(rm -rf *)\nWebSearch",
    )

    st.subheader("Hooks")
    hooks: dict[str, list] = {}
    for event in HOOK_EVENTS:
        with st.expander(f"{event} hooks"):
            raw = st.text_area(
                f"Commands for {event} (one per line)",
                height=60,
                key=f"hook_{event}",
                placeholder="echo 'hook fired' >> /tmp/claude_hooks.log",
            )
            matcher = st.text_input(
                "Tool matcher (leave blank for *)",
                key=f"matcher_{event}",
                placeholder="Bash",
            )
            cmds = [c.strip() for c in raw.strip().splitlines() if c.strip()]
            if cmds:
                hooks[event] = [
                    {
                        "matcher": matcher.strip() or "*",
                        "hooks": [{"type": "command", "command": cmd} for cmd in cmds],
                    }
                ]

    st.subheader("Environment variables")
    env_raw = st.text_area(
        "KEY=VALUE pairs (one per line)",
        height=80,
        placeholder="CLAUDE_ENV=production\nCUSTOM_TOOL_PATH=/usr/local/bin",
    )

    st.subheader("Misc")
    include_coauthored = st.checkbox("Add model in git commit co-author footer", value=True)
    clean_todos = st.checkbox("Allow Claude to manage todo list", value=True)

# Build settings object
allow_list = [l.strip() for l in allow_raw.strip().splitlines() if l.strip()]
deny_list = [l.strip() for l in deny_raw.strip().splitlines() if l.strip()]
env_dict: dict[str, str] = {}
for line in env_raw.strip().splitlines():
    if "=" in line:
        k, _, v = line.partition("=")
        env_dict[k.strip()] = v.strip()

settings: dict = {}
if allow_list or deny_list:
    settings["permissions"] = {}
    if allow_list:
        settings["permissions"]["allow"] = allow_list
    if deny_list:
        settings["permissions"]["deny"] = deny_list

if hooks:
    settings["hooks"] = hooks

if env_dict:
    settings["env"] = env_dict

if include_coauthored:
    settings["includeCoAuthoredBy"] = True

output = pretty_json(settings) if settings else pretty_json({})

with col_preview:
    st.subheader("Preview")
    st.code(output, language="json")

    st.download_button(
        label="Download settings.json",
        data=to_download_bytes(output),
        file_name="settings.json",
        mime="application/json",
    )

    placement = st.radio("Placement", ["~/.claude/settings.json (user)", ".claude/settings.json (project)"])
    st.caption(f"Save as: `{'~/.claude/settings.json' if 'user' in placement else '.claude/settings.json'}`")

    if st.button("Stage artifact"):
        fname = "settings.json"
        st.session_state["artifacts"][fname] = output
        st.success(f"Staged as `{fname}`.")
