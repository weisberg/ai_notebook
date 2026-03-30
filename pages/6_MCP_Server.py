"""
Builder: MCP Server configuration block
"""

import json
import streamlit as st
from utils.export import to_download_bytes, pretty_json

st.title("MCP Server Builder")
st.caption(
    "Build a server entry for `claude_desktop_config.json` or Claude Code's MCP config. "
    "Supports stdio and SSE/HTTP transports."
)

TRANSPORT_TYPES = ["stdio", "sse", "http"]

col_form, col_preview = st.columns([1, 1], gap="large")

with col_form:
    st.subheader("Server identity")
    server_name = st.text_input("Server name (key in mcpServers)", placeholder="my-tool-server")
    transport = st.selectbox("Transport", TRANSPORT_TYPES)

    if transport == "stdio":
        command = st.text_input("Command", placeholder="npx")
        args_raw = st.text_input("Args (comma-separated)", placeholder="-y, @modelcontextprotocol/server-filesystem, /tmp")
        url = ""
    else:
        command = ""
        args_raw = ""
        url = st.text_input("URL", placeholder="http://localhost:3000/sse")

    st.subheader("Environment variables")
    env_raw = st.text_area(
        "KEY=VALUE pairs (one per line)",
        height=100,
        placeholder="API_KEY=sk-...\nBASE_URL=https://api.example.com",
    )

    st.subheader("Tool filter (optional)")
    allowed_tools_raw = st.text_input(
        "Allowed tools (comma-separated, leave blank for all)",
        placeholder="read_file, list_directory",
    )

    st.subheader("Wrap in full config")
    wrap = st.checkbox("Output full claude_desktop_config.json wrapper", value=False)

# Build server block
args = [a.strip() for a in args_raw.split(",") if a.strip()] if args_raw else []
env_dict: dict[str, str] = {}
for line in env_raw.strip().splitlines():
    if "=" in line:
        k, _, v = line.partition("=")
        env_dict[k.strip()] = v.strip()

server_block: dict = {"type": transport}
if transport == "stdio":
    server_block["command"] = command or "<command>"
    if args:
        server_block["args"] = args
else:
    server_block["url"] = url or "<url>"

if env_dict:
    server_block["env"] = env_dict

allowed_tools = [t.strip() for t in allowed_tools_raw.split(",") if t.strip()]
if allowed_tools:
    server_block["allowedTools"] = allowed_tools

name_key = server_name.strip() or "my-server"

if wrap:
    full_config = {"mcpServers": {name_key: server_block}}
    output = pretty_json(full_config)
    dl_filename = "claude_desktop_config.json"
else:
    snippet = {name_key: server_block}
    output = pretty_json(snippet)
    dl_filename = f"{name_key}_mcp.json"

with col_preview:
    st.subheader("Preview")
    st.code(output, language="json")

    st.download_button(
        label=f"Download {dl_filename}",
        data=to_download_bytes(output),
        file_name=dl_filename,
        mime="application/json",
    )

    if st.button("Stage artifact"):
        st.session_state["artifacts"][dl_filename] = output
        st.success(f"Staged as `{dl_filename}`.")
