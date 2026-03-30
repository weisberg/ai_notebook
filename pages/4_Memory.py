"""
Builder: Claude Code Memory Entry
"""

import streamlit as st
from utils.export import to_download_bytes
from utils.templates import MEMORY_TEMPLATE

st.title("Memory Builder")
st.caption(
    "Memory files live in `~/.claude/projects/<project>/memory/` and are indexed by `MEMORY.md`. "
    "Each file records a single typed memory (user / feedback / project / reference)."
)

MEMORY_TYPES = ["user", "feedback", "project", "reference"]

TYPE_HINTS = {
    "user": "Information about the user's role, goals, and preferences.",
    "feedback": (
        "Guidance on how to approach work — corrections and confirmed approaches.\n\n"
        "Structure: lead with the rule, then **Why:** and **How to apply:** lines."
    ),
    "project": (
        "Ongoing work context, goals, decisions, and deadlines.\n\n"
        "Structure: lead with the fact/decision, then **Why:** and **How to apply:** lines."
    ),
    "reference": "Pointers to external systems (Linear projects, dashboards, Slack channels, etc.).",
}

col_form, col_preview = st.columns([1, 1], gap="large")

with col_form:
    st.subheader("Fields")

    memory_type = st.selectbox("Type", MEMORY_TYPES)
    st.caption(TYPE_HINTS[memory_type])

    name = st.text_input("Name (human-readable title)", placeholder="User is a senior Go engineer")
    description = st.text_input(
        "Description (one-line — used to decide relevance)",
        placeholder="User has deep Go expertise but is new to this project's React frontend.",
    )
    filename = st.text_input(
        "Filename (no extension)",
        placeholder="user_role",
    )

    st.markdown("**Content**")
    if memory_type in ("feedback", "project"):
        content = st.text_area(
            "Content",
            height=200,
            placeholder=(
                "Lead with the rule or fact.\n\n"
                "**Why:** reason the user gave.\n\n"
                "**How to apply:** when this guidance kicks in."
            ),
        )
    else:
        content = st.text_area(
            "Content",
            height=200,
            placeholder="Write the memory content here.",
        )

    st.markdown("**MEMORY.md index line**")
    index_hint = st.text_input(
        "One-line hook for MEMORY.md (≤ 150 chars)",
        placeholder="Senior Go dev, new to project's React layer — frame frontend answers in Go terms.",
    )

output = MEMORY_TEMPLATE.format(
    name=name or "<name>",
    description=description or "<description>",
    memory_type=memory_type,
    content=content or "<content>",
)

safe_filename = (filename or "memory_entry").lower().replace(" ", "_")
md_filename = f"{safe_filename}.md"
index_line = f"- [{name or '<name>'}]({md_filename}) — {index_hint or '<hook>'}"

with col_preview:
    st.subheader("Memory file preview")
    st.code(output, language="markdown")

    st.subheader("MEMORY.md index line")
    st.code(index_line, language="markdown")

    st.download_button(
        label="Download memory file",
        data=to_download_bytes(output),
        file_name=md_filename,
        mime="text/markdown",
    )

    if st.button("Stage artifact"):
        key = f"memory/{md_filename}"
        st.session_state["artifacts"][key] = output
        if "MEMORY.md" not in st.session_state["artifacts"]:
            st.session_state["artifacts"]["MEMORY.md"] = "# Memory Index\n\n"
        if index_line not in st.session_state["artifacts"]["MEMORY.md"]:
            st.session_state["artifacts"]["MEMORY.md"] += index_line + "\n"
        st.success(f"Staged `{key}` and updated `MEMORY.md`.")
