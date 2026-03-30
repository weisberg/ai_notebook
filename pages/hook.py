"""
Builder: Hook Script
Builds PreToolUse/PostToolUse/Stop/Notification/SubagentStop hook scripts.
Includes a simulator to test hooks with sample inputs.
"""
from __future__ import annotations
import json
import os
import subprocess
import tempfile

import streamlit as st
from utils.export import to_download_bytes

st.title("Hook Builder")
st.caption(
    "Hooks are shell scripts triggered by Claude Code events. "
    "They are the highest-leverage governance mechanism — they intercept every tool call."
)

# ── State shim ────────────────────────────────────────────────────────────────

if "plugin" not in st.session_state:
    st.session_state["plugin"] = {"name": "", "version": "0.1.0", "author": "",
                                   "description": "", "tags": "", "category": "General",
                                   "artifacts": {}}
st.session_state["artifacts"] = st.session_state["plugin"]["artifacts"]
artifacts: dict[str, str] = st.session_state["plugin"]["artifacts"]

# ── Tabs ──────────────────────────────────────────────────────────────────────

tab_build, tab_simulate = st.tabs(["Build", "Simulator"])


# ══════════════════════════════════════════════════════════════════════════════
# Tab: Build
# ══════════════════════════════════════════════════════════════════════════════

_HOOK_EVENTS = ["PreToolUse", "PostToolUse", "Stop", "Notification", "SubagentStop"]

_EVENT_DOCS = {
    "PreToolUse": "Fires **before** a tool executes. Exit `2` to block. Exit `1` to warn. Exit `0` to allow.",
    "PostToolUse": "Fires **after** a tool executes. Has access to `CLAUDE_TOOL_OUTPUT`. Cannot block.",
    "Stop": "Fires when Claude finishes a task. Useful for notifications and post-task checks.",
    "Notification": "Fires when Claude sends a notification. Route to Slack, desktop, or webhook.",
    "SubagentStop": "Fires when a subagent finishes. Useful for aggregating subagent results.",
}

_STARTER_SCRIPTS = {
    "PreToolUse": """\
#!/usr/bin/env bash
# PreToolUse hook — exit 2 to block, exit 1 to warn, exit 0 to allow
set -e

TOOL="${CLAUDE_TOOL_NAME:-unknown}"
INPUT="${CLAUDE_TOOL_INPUT:-}"

# Example: block dangerous patterns
# if echo "$INPUT" | grep -qE 'rm\\s+-rf|DROP\\s+TABLE'; then
#   echo "BLOCKED: Dangerous pattern detected." >&2
#   exit 2
# fi

exit 0
""",
    "PostToolUse": """\
#!/usr/bin/env bash
# PostToolUse hook — log tool calls
set -e

TOOL="${CLAUDE_TOOL_NAME:-unknown}"
INPUT_SUMMARY=$(echo "${CLAUDE_TOOL_INPUT:-}" | head -c 256)
OUTPUT_SUMMARY=$(echo "${CLAUDE_TOOL_OUTPUT:-}" | head -c 256)
TIMESTAMP=$(date -u +"%Y-%m-%dT%H:%M:%SZ")

echo "[${TIMESTAMP}] ${TOOL}" >&2

exit 0
""",
    "Stop": """\
#!/usr/bin/env bash
# Stop hook — runs when Claude finishes a task

if command -v osascript &>/dev/null; then
  osascript -e 'display notification "Task completed" with title "Claude Code"'
elif command -v notify-send &>/dev/null; then
  notify-send "Claude Code" "Task completed"
fi

exit 0
""",
    "Notification": """\
#!/usr/bin/env bash
# Notification hook — handle Claude Code notifications

NOTIFICATION="${CLAUDE_NOTIFICATION:-}"
echo "Notification: $NOTIFICATION" >&2

exit 0
""",
    "SubagentStop": """\
#!/usr/bin/env bash
# SubagentStop hook — runs when a subagent finishes

AGENT_ID="${CLAUDE_SUBAGENT_ID:-unknown}"
echo "Subagent ${AGENT_ID} completed" >&2

exit 0
""",
}

with tab_build:
    col_form, col_preview = st.columns([1, 1], gap="large")

    with col_form:
        hook_name = st.text_input(
            "Hook filename (no extension)",
            placeholder="bash-safety",
            key="hook_name",
        )

        event = st.selectbox("Hook event", _HOOK_EVENTS, key="hook_event")
        st.caption(_EVENT_DOCS.get(event, ""))

        matcher = st.text_input(
            "Tool matcher (leave `*` for all tools)",
            value="*",
            placeholder="Bash  or  Write  or  *",
            key="hook_matcher",
            help="Filter which tool triggers this hook. E.g., `Bash` for only Bash calls.",
        )

        # Load starter script when event changes
        starter_key = f"hook_script_starter_{event}"
        if starter_key not in st.session_state:
            st.session_state[starter_key] = _STARTER_SCRIPTS.get(event, "#!/usr/bin/env bash\n\nexit 0\n")

        script_body = st.text_area(
            "Script body",
            value=st.session_state.get("hook_script_override", st.session_state[starter_key]),
            height=320,
            key="hook_script",
        )

        st.caption(
            "💡 For pre-built hook templates, open the **Component Library → Hook Templates** tab."
        )

    # Build settings.json hook entry
    matcher_val = matcher.strip() or "*"
    hook_entry = {
        "hooks": {
            event: [
                {
                    "matcher": matcher_val,
                    "hooks": [
                        {
                            "type": "command",
                            "command": f"bash .claude/hooks/{(hook_name or 'my-hook')}.sh",
                        }
                    ],
                }
            ]
        }
    }

    with col_preview:
        st.subheader("Script preview")
        st.code(script_body, language="bash")

        st.subheader("settings.json wiring")
        st.code(json.dumps(hook_entry, indent=2), language="json")

        safe_name = (hook_name or "hook").lower().replace(" ", "-")
        filename = f"{safe_name}.sh"

        col_dl, col_stage = st.columns(2)
        with col_dl:
            st.download_button(
                label="Download script",
                data=to_download_bytes(script_body),
                file_name=filename,
                mime="text/x-shellscript",
            )
        with col_stage:
            if st.button("Stage to plugin", type="primary", key="hook_stage"):
                hook_key = f"hooks/{filename}"
                artifacts[hook_key] = script_body

                # Wire into settings.json
                settings_raw = artifacts.get("settings.json", "{}")
                try:
                    settings_obj = json.loads(settings_raw)
                except json.JSONDecodeError:
                    settings_obj = {}

                hooks_cfg = settings_obj.setdefault("hooks", {})
                entry = {
                    "matcher": matcher_val,
                    "hooks": [{"type": "command",
                               "command": f"bash .claude/hooks/{filename}"}],
                }
                hooks_cfg.setdefault(event, []).append(entry)
                artifacts["settings.json"] = json.dumps(settings_obj, indent=2)
                st.success(f"Staged `{hook_key}` and wired into `settings.json`.")


# ══════════════════════════════════════════════════════════════════════════════
# Tab: Simulator
# ══════════════════════════════════════════════════════════════════════════════

with tab_simulate:
    st.markdown(
        "Test hook scripts **locally** by running them with simulated Claude Code environment "
        "variables. Hooks are executed in a temporary directory with a 5-second timeout."
    )
    st.warning(
        "⚠️ The script runs as your local user. Only simulate hooks you trust. "
        "This calls your system's `/bin/bash`."
    )

    # Select script to simulate
    staged_hooks = {k: v for k, v in artifacts.items() if k.startswith("hooks/")}

    sim_source = st.radio(
        "Script source",
        ["Staged hook", "Paste script"],
        horizontal=True,
        key="sim_source",
    )

    if sim_source == "Staged hook" and staged_hooks:
        sim_hook_key = st.selectbox("Select hook", list(staged_hooks.keys()), key="sim_hook_key")
        sim_script = staged_hooks[sim_hook_key]
        st.code(sim_script, language="bash")
    elif sim_source == "Staged hook":
        st.info("No hooks staged yet. Use the Build tab to create one.")
        sim_script = ""
    else:
        sim_script = st.text_area(
            "Paste script",
            value="#!/usr/bin/env bash\necho 'Hello from hook'\nexit 0",
            height=200,
            key="sim_paste",
        )

    st.markdown("---")
    st.subheader("Simulation inputs")

    col_env1, col_env2 = st.columns(2)
    with col_env1:
        sim_tool_name = st.text_input(
            "CLAUDE_TOOL_NAME",
            value="Bash",
            key="sim_tool_name",
            help="The tool name Claude Code is about to use",
        )
        sim_event_type = st.selectbox(
            "Hook event (for context)",
            _HOOK_EVENTS,
            key="sim_event",
        )
    with col_env2:
        sim_tool_input = st.text_area(
            "CLAUDE_TOOL_INPUT",
            value='{"command": "ls -la"}',
            height=100,
            key="sim_tool_input",
            help="JSON input to the tool",
        )
        sim_tool_output = st.text_area(
            "CLAUDE_TOOL_OUTPUT (PostToolUse only)",
            value="",
            height=68,
            key="sim_tool_output",
            help="The output from the previous tool call",
        )

    if st.button("▶ Simulate", type="primary", disabled=not sim_script.strip()):
        env = os.environ.copy()
        env["CLAUDE_TOOL_NAME"] = sim_tool_name
        env["CLAUDE_TOOL_INPUT"] = sim_tool_input
        env["CLAUDE_TOOL_OUTPUT"] = sim_tool_output
        env["CLAUDE_NOTIFICATION"] = ""

        with tempfile.TemporaryDirectory() as tmpdir:
            script_path = os.path.join(tmpdir, "hook.sh")
            with open(script_path, "w") as f:
                f.write(sim_script)
            os.chmod(script_path, 0o755)

            try:
                result = subprocess.run(
                    ["/bin/bash", script_path],
                    env=env,
                    capture_output=True,
                    text=True,
                    timeout=5,
                    cwd=tmpdir,
                )
                exit_code = result.returncode
                stdout = result.stdout
                stderr = result.stderr
            except subprocess.TimeoutExpired:
                exit_code = -1
                stdout = ""
                stderr = "ERROR: Script timed out after 5 seconds"
            except Exception as e:
                exit_code = -1
                stdout = ""
                stderr = f"ERROR: {e}"

        st.markdown("### Result")
        col_code, col_interp = st.columns(2)
        with col_code:
            if exit_code == 0:
                st.success(f"Exit code: {exit_code} — Tool would be **allowed**")
            elif exit_code == 2:
                st.error(f"Exit code: {exit_code} — Tool would be **BLOCKED**")
            elif exit_code == 1:
                st.warning(f"Exit code: {exit_code} — Warning logged, tool **allowed**")
            else:
                st.error(f"Exit code: {exit_code}")
        with col_interp:
            interp = {
                0: "✅ Tool execution proceeds normally",
                1: "⚠️ Warning shown to user, execution continues",
                2: "🚫 Tool execution blocked — Claude will be told the tool was denied",
            }.get(exit_code, f"❓ Unexpected exit code {exit_code}")
            st.markdown(interp)

        if stdout:
            st.markdown("**stdout:**")
            st.code(stdout)
        if stderr:
            st.markdown("**stderr:**")
            st.code(stderr)
