"""
Builder: Claude Code Rule (.claude/rules/)
"""
from __future__ import annotations

import streamlit as st
from utils.export import to_download_bytes
from utils.library import COMMON_GLOB_PATTERNS
from utils.validation import validate_rule

st.title("Rule Builder")
st.caption(
    "Rules are Markdown files in `.claude/rules/`. They are always loaded (unconditional) "
    "or only when Claude reads matching files (path-scoped). Each rule should cover one concern."
)

col_form, col_preview = st.columns([1, 1], gap="large")

with col_form:
    st.subheader("Fields")

    rule_name = st.text_input(
        "Rule filename (no extension)",
        placeholder="testing-standards",
    )

    scope = st.radio(
        "Scope",
        ["Unconditional", "Path-scoped"],
        horizontal=True,
        help=(
            "**Unconditional** — rule text loads in every session. "
            "**Path-scoped** — only loads when Claude opens a matching file. "
            "Path-scoped rules save instruction budget."
        ),
    )

    paths_input = ""
    if scope == "Path-scoped":
        st.markdown("**Glob patterns** — one per line")

        # Quick-add chips
        st.markdown("Quick-add:")
        chip_cols = st.columns(4)
        chip_idx = 0
        for pattern, label in COMMON_GLOB_PATTERNS[:8]:
            with chip_cols[chip_idx % 4]:
                if st.button(pattern, key=f"chip_{pattern}", help=label, use_container_width=True):
                    current = st.session_state.get("rule_paths_raw", "")
                    lines = [l.strip() for l in current.splitlines() if l.strip()]
                    if pattern not in lines:
                        lines.append(pattern)
                    st.session_state["rule_paths_raw"] = "\n".join(lines)
            chip_idx += 1

        paths_input = st.text_area(
            "Patterns",
            value=st.session_state.get("rule_paths_raw", ""),
            height=100,
            placeholder="src/api/**/*.ts\n**/*.test.ts",
            key="rule_paths_raw",
            label_visibility="collapsed",
        )

    body = st.text_area(
        "Rule body (Markdown)",
        height=300,
        placeholder=(
            "# My Rule\n\n"
            "- Convention one\n"
            "- Convention two\n"
            "- Convention three\n"
        ),
    )

# ── Build output ─────────────────────────────────────────────────────────────

fm_lines: list[str] = []

if scope == "Path-scoped":
    raw_paths = [p.strip() for p in paths_input.splitlines() if p.strip()]
    if raw_paths:
        yaml_list = "\n".join(f"  - \"{p}\"" for p in raw_paths)
        fm_lines.append(f"paths:\n{yaml_list}")

if fm_lines:
    frontmatter = "---\n" + "\n".join(fm_lines) + "\n---\n\n"
else:
    frontmatter = ""

output = frontmatter + (body.strip() or "# Rule body\n")

# ── Preview + validation ──────────────────────────────────────────────────────

warnings = validate_rule(output)

with col_preview:
    st.subheader("Preview")

    if warnings:
        for w in warnings:
            st.warning(w)

    st.code(output, language="markdown")

    safe_name = (rule_name or "rule").lower().replace(" ", "-")
    filename = f"{safe_name}.md"

    st.download_button(
        label="Download rule",
        data=to_download_bytes(output),
        file_name=filename,
        mime="text/markdown",
    )

    if st.button("Stage to plugin", type="primary"):
        key = f"rules/{filename}"
        if "plugin" not in st.session_state:
            st.session_state["plugin"] = {"artifacts": {}}
        st.session_state["plugin"]["artifacts"][key] = output
        st.session_state["artifacts"] = st.session_state["plugin"]["artifacts"]
        st.success(f"Staged as `{key}`.")
