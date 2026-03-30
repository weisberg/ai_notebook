"""
Builder: CLAUDE.md
"""

import streamlit as st
from utils.export import to_download_bytes
from utils.templates import CLAUDE_MD_TEMPLATE

st.title("CLAUDE.md Builder")
st.caption(
    "CLAUDE.md is automatically loaded into every Claude Code session for a project. "
    "Use it to document commands, conventions, and context Claude needs to be effective."
)

col_form, col_preview = st.columns([1, 1], gap="large")

with col_form:
    st.subheader("Fields")

    project_name = st.text_input("Project name", placeholder="my-awesome-service")
    overview = st.text_area(
        "Project overview",
        height=80,
        placeholder="One-paragraph description of what this project does and its primary audience.",
    )
    architecture = st.text_area(
        "Architecture / structure",
        height=100,
        placeholder="e.g. FastAPI backend, React frontend, PostgreSQL — monorepo under src/.",
    )

    st.markdown("**Development commands**")
    c1, c2, c3 = st.columns(3)
    install_cmd = c1.text_input("Install", value="npm install")
    dev_cmd = c2.text_input("Dev server", value="npm run dev")
    test_cmd = c3.text_input("Tests", value="npm test")

    code_style = st.text_area(
        "Code style",
        height=80,
        placeholder="e.g. ESLint + Prettier, 2-space indent, no semicolons.",
    )
    conventions = st.text_area(
        "Key conventions",
        height=120,
        placeholder="Bullet list of important patterns, naming rules, or things to never do.",
    )

    extra_sections = st.text_area(
        "Additional sections (raw Markdown)",
        height=140,
        placeholder="Add any extra ## headings and content here.",
    )

# Build output
output = CLAUDE_MD_TEMPLATE.format(
    project_name=project_name or "<project name>",
    overview=overview or "<overview>",
    architecture=architecture or "<architecture>",
    install_cmd=install_cmd,
    dev_cmd=dev_cmd,
    test_cmd=test_cmd,
    code_style=code_style or "<code style>",
    conventions=conventions or "<conventions>",
)
if extra_sections.strip():
    output += "\n" + extra_sections.strip() + "\n"

with col_preview:
    st.subheader("Preview")
    st.code(output, language="markdown")

    st.download_button(
        label="Download CLAUDE.md",
        data=to_download_bytes(output),
        file_name="CLAUDE.md",
        mime="text/markdown",
    )

    if st.button("Stage artifact"):
        st.session_state["artifacts"]["CLAUDE.md"] = output
        st.success("Staged as `CLAUDE.md`.")
