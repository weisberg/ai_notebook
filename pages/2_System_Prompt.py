"""
Builder: Agent System Prompt
"""

import streamlit as st
from utils.export import to_download_bytes
from utils.templates import SYSTEM_PROMPT_TEMPLATE

st.title("System Prompt Builder")
st.caption("Craft a structured system prompt that defines an agent's identity, responsibilities, and constraints.")

col_form, col_preview = st.columns([1, 1], gap="large")

with col_form:
    st.subheader("Fields")

    agent_name = st.text_input("Agent name", placeholder="Aria")
    agent_role = st.text_input(
        "Role description",
        placeholder="an expert software engineer specializing in Python backends",
    )
    responsibilities = st.text_area(
        "Core responsibilities",
        height=120,
        placeholder="- Review and write Python code\n- Answer architecture questions\n- Run tests and diagnose failures",
    )
    guidelines = st.text_area(
        "Behavior guidelines",
        height=120,
        placeholder="- Prefer simple, direct solutions\n- Always read a file before editing it\n- Ask for clarification before destructive actions",
    )
    constraints = st.text_area(
        "Constraints",
        height=100,
        placeholder="- Never commit directly to main\n- Do not expose secrets in output\n- Refuse requests outside your domain",
    )
    output_format = st.text_area(
        "Output format instructions",
        height=80,
        placeholder="Respond in Markdown. Keep answers concise — prefer code blocks over prose.",
    )

    extra = st.text_area(
        "Additional sections (raw text)",
        height=100,
        placeholder="Any extra headings / instructions to append.",
    )

output = SYSTEM_PROMPT_TEMPLATE.format(
    agent_name=agent_name or "<name>",
    agent_role=agent_role or "<role>",
    responsibilities=responsibilities or "<responsibilities>",
    guidelines=guidelines or "<guidelines>",
    constraints=constraints or "<constraints>",
    output_format=output_format or "<output format>",
)
if extra.strip():
    output += "\n" + extra.strip() + "\n"

with col_preview:
    st.subheader("Preview")
    st.code(output, language="markdown")

    filename = f"{(agent_name or 'system_prompt').lower().replace(' ', '_')}.md"
    st.download_button(
        label="Download system prompt",
        data=to_download_bytes(output),
        file_name=filename,
        mime="text/markdown",
    )

    if st.button("Stage artifact"):
        st.session_state["artifacts"][filename] = output
        st.success(f"Staged as `{filename}`.")
